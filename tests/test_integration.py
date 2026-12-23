"""Tests with a running Home Assistant."""

from __future__ import annotations

from typing import Any

import pytest
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.scan2list.const import DOMAIN, EVENT_UNKNOWN

TODO = "todo.shopping_list"
OFF = "https://world.openfoodfacts.org/api/v2/product/{}.json"
OBF = "https://world.openbeautyfacts.org/api/v2/product/{}.json"


async def _items(hass: HomeAssistant) -> list[str]:
    resp = await hass.services.async_call(
        "todo",
        "get_items",
        {"entity_id": TODO, "status": ["needs_action"]},
        blocking=True,
        return_response=True,
    )
    return [i["summary"] for i in resp[TODO]["items"]]


async def _setup(hass: HomeAssistant, **options: Any) -> MockConfigEntry:
    data = {
        "input": "keyboard_remote",
        "todo_entity": TODO,
        "device_filter": "",
        "sources": ["openfoodfacts", "openbeautyfacts"],
        "duplicate_window": 5,
        "skip_if_on_list": True,
        "include_brand": False,
        "unknown_mode": "add_placeholder",
        **options,
    }
    entry = MockConfigEntry(domain=DOMAIN, title="Küche", data=data)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _scan(hass: HomeAssistant, code: str) -> dict:
    return await hass.services.async_call(
        DOMAIN, "scan", {"barcode": code}, blocking=True, return_response=True
    )


async def test_config_flow(hass: HomeAssistant, shopping_list) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "name": "Küche",
            "input": "keyboard_remote",
            "todo_entity": TODO,
            "device_filter": " Netum ",
            "sources": ["openfoodfacts"],
            "duplicate_window": 3.0,
            "skip_if_on_list": True,
            "include_brand": True,
            "unknown_mode": "ignore",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Küche"
    assert result["data"]["device_filter"] == "Netum"
    assert result["data"]["duplicate_window"] == 3

    entry = hass.config_entries.async_entries(DOMAIN)[0]
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            "todo_entity": TODO,
            "sources": [],
            "duplicate_window": 0,
            "skip_if_on_list": False,
            "include_brand": False,
            "unknown_mode": "ignore",
        },
    )
    assert result["errors"] == {"sources": "no_sources"}


async def test_scan_lookup_duplicate_and_on_list(
    hass: HomeAssistant, shopping_list, aioclient_mock
) -> None:
    aioclient_mock.get(OFF.format("4006381333931"), status=404)
    aioclient_mock.get(
        OBF.format("4006381333931"),
        json={"status": 1, "product": {"product_name": "Duschgel", "brands": "Balea"}},
    )
    hass.config.language = "de"
    await _setup(hass)

    res = await _scan(hass, "4006381333931")
    assert res["result"] == "added"
    assert res["source"] == "openbeautyfacts"
    assert await _items(hass) == ["Duschgel"]
    state = hass.states.get("sensor.kuche_letzter_scan")
    assert state.state == "Duschgel"
    assert state.attributes["barcode"] == "4006381333931"

    res = await _scan(hass, "4006381333931")
    assert res["result"] == "duplicate"

    # Outside the duplicate window: comes from the local DB, already on the list
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    entry.runtime_data._last_scan.clear()
    calls = aioclient_mock.call_count
    res = await _scan(hass, "4006381333931")
    assert res["result"] == "already_on_list"
    assert aioclient_mock.call_count == calls  # no new lookup
    assert hass.data[DOMAIN].db.get("4006381333931")["count"] == 2


async def test_unknown_and_manual_mapping(
    hass: HomeAssistant, shopping_list, aioclient_mock
) -> None:
    aioclient_mock.get(OFF.format("96385074"), json={"status": 0})
    aioclient_mock.get(OBF.format("96385074"), json={"status": 0})
    hass.config.language = "de"
    await _setup(hass, duplicate_window=0)
    events = []
    hass.bus.async_listen(EVENT_UNKNOWN, events.append)

    res = await _scan(hass, "96385074")
    await hass.async_block_till_done()
    assert res["result"] == "added"
    assert res["known"] is False
    assert await _items(hass) == ["Unbekannt 5074"]
    assert len(events) == 1

    await hass.services.async_call(
        DOMAIN,
        "set_product",
        {"barcode": "96385074", "name": "Hundefutter", "brand": "Rinti"},
        blocking=True,
    )
    # the open placeholder entry was renamed, so the product is already listed
    assert await _items(hass) == ["Hundefutter"]
    res = await _scan(hass, "96385074")
    assert res["result"] == "already_on_list"
    assert res["source"] == "manual"

    await hass.services.async_call(
        DOMAIN, "delete_product", {"barcode": "96385074"}, blocking=True
    )
    assert hass.data[DOMAIN].db.get("96385074") is None


async def test_unknown_ignored(
    hass: HomeAssistant, shopping_list, aioclient_mock
) -> None:
    aioclient_mock.get(OFF.format("12345670"), json={"status": 0})
    await _setup(hass, sources=["openfoodfacts"], unknown_mode="ignore")
    res = await _scan(hass, "12345670")
    assert res["result"] == "unknown_ignored"
    assert await _items(hass) == []


async def test_keyboard_remote_two_scanners(
    hass: HomeAssistant, shopping_list, aioclient_mock
) -> None:
    aioclient_mock.get(
        OFF.format("4006381333931"),
        json={
            "status": 1,
            "product": {"product_name": "Milch", "brands": "Weihenstephan"},
        },
    )
    await _setup(hass, device_filter="Netum", include_brand=True)
    await _setup(
        hass, device_filter="Other", sources=["openfoodfacts"], todo_entity="todo.none"
    )

    digits = {
        "1": 2,
        "2": 3,
        "3": 4,
        "4": 5,
        "5": 6,
        "6": 7,
        "7": 8,
        "8": 9,
        "9": 10,
        "0": 11,
    }
    for c in "4006381333931":
        hass.bus.async_fire(
            "keyboard_remote_command_received",
            {
                "key_code": digits[c],
                "type": "key_up",
                "device_name": "Netum USB Scanner",
                "device_descriptor": "/dev/input/event5",
            },
        )
    hass.bus.async_fire(
        "keyboard_remote_command_received",
        {
            "key_code": 28,
            "type": "key_up",
            "device_name": "Netum USB Scanner",
            "device_descriptor": "/dev/input/event5",
        },
    )
    await hass.async_block_till_done()
    assert await _items(hass) == ["Weihenstephan Milch"]


async def test_unload(hass: HomeAssistant, shopping_list) -> None:
    entry = await _setup(hass)
    assert await hass.config_entries.async_unload(entry.entry_id)
    with pytest.raises(ServiceValidationError):
        await _scan(hass, "4006381333931")


async def test_lookup_failure_not_unknown(
    hass: HomeAssistant, shopping_list, aioclient_mock
) -> None:
    code = "4006381333931"
    aioclient_mock.get(OFF.format(code), status=503)
    aioclient_mock.get(OBF.format(code), json={"status": 0})
    await _setup(hass)
    events = []
    hass.bus.async_listen(EVENT_UNKNOWN, events.append)
    result = await _scan(hass, code)
    assert result["result"] == "error"
    assert await _items(hass) == []
    assert not events
    assert hass.data[DOMAIN].db.get(code) is None
    assert (await _scan(hass, code))[
        "result"
    ] == "error"  # immediate retry, not duplicate


async def test_lookup_malformed_source_falls_back(
    hass: HomeAssistant, shopping_list, aioclient_mock
) -> None:
    code = "4006381333931"
    aioclient_mock.get(OFF.format(code), json=["invalid"])
    aioclient_mock.get(
        OBF.format(code), json={"status": 1, "product": {"product_name": "Duschgel"}}
    )
    await _setup(hass)
    assert (await _scan(hass, code))["category"] == "drugstore"
    assert await _items(hass) == ["Duschgel"]


async def test_non_product_codes_not_listed(hass: HomeAssistant, shopping_list) -> None:
    await _setup(hass, duplicate_window=0)
    for code in ("Z6VO7WJ1N9ZKD1PVQGL04D7", "HTTPS://EXAMPLE.COM/X"):
        res = await _scan(hass, code)
        assert res["result"] == "not_a_product"
    assert await _items(hass) == []
