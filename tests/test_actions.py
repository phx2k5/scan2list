# ruff: noqa: F811, RUF100
"""Printable action codes: quantity, undo and info."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from .test_integration import _items, _scan, _setup
from .test_v02 import MILK, milk  # noqa: F401


def _db(hass: HomeAssistant):
    return hass.data["scan2list"].db


async def test_quantity_barcode_applies_to_next_scan(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    res = await _scan(hass, "S2L-QTY-6")
    assert res["result"] == "quantity_set"
    assert hass.states.get("number.kuche_next_scan_quantity").state == "6"
    await _scan(hass, "S2L-RESTOCK")
    res = await _scan(hass, MILK)
    assert res["result"] == "restocked" and res["quantity"] == 6
    assert _db(hass).get(MILK)["stock"] == 6
    assert hass.states.get("number.kuche_next_scan_quantity").state == "1"


async def test_undo_restock(hass: HomeAssistant, shopping_list, milk) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, "S2L-QTY-2")
    await _scan(hass, MILK)
    assert _db(hass).get(MILK)["stock"] == 2
    res = await _scan(hass, "S2L-UNDO")
    assert res["result"] == "undone"
    assert _db(hass).get(MILK)["stock"] == 0
    # nothing left to undo
    assert (await _scan(hass, "S2L-UNDO"))["result"] == "nothing_to_undo"


async def test_undo_list_entry(hass: HomeAssistant, shopping_list, milk) -> None:
    await _setup(hass, duplicate_window=0)
    await _scan(hass, MILK)
    assert await _items(hass) == ["Milch"]
    assert (await _scan(hass, "S2L-UNDO"))["result"] == "undone"
    assert await _items(hass) == []
    # the product can be scanned again right away
    assert (await _scan(hass, MILK))["result"] == "added"


async def test_info_scan_does_not_book(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=5)
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, MILK)
    stock = _db(hass).get(MILK)["stock"]
    await _scan(hass, "S2L-CONSUME")
    assert (await _scan(hass, "S2L-INFO"))["result"] == "info"
    res = await _scan(hass, MILK)
    assert res["result"] == "info"
    assert "Milch" in res["item"]
    assert _db(hass).get(MILK)["stock"] == stock
    assert await _items(hass) == []
    # info is used up: the next scan books again
    assert (await _scan(hass, MILK))["result"] != "info"


async def test_announce_after_scan(hass: HomeAssistant, shopping_list, milk) -> None:
    from pytest_homeassistant_custom_component.common import async_mock_service

    calls = async_mock_service(hass, "notify", "send_message")
    hass.config.language = "de"
    await _setup(
        hass,
        pantry_enabled=True,
        duplicate_window=0,
        announce_entity="notify.kuche_echo_speak",
    )
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, "S2L-QTY-2")
    await _scan(hass, MILK)
    await hass.async_block_till_done(wait_background_tasks=True)
    messages = [c.data["message"] for c in calls]
    assert "Einlagern" in messages
    assert "Milch, jetzt 2" in messages
    assert calls[0].data["entity_id"] == "notify.kuche_echo_speak"


async def test_settings_websocket(
    hass: HomeAssistant, shopping_list, hass_ws_client
) -> None:
    entry = await _setup(hass, duplicate_window=0)
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "scan2list/settings"})
    result = (await client.receive_json())["result"]
    keys = {f["key"] for f in result["fields"]}
    assert {
        "todo_entity",
        "announce_entity",
        "ai_task_entity",
        "pantry_enabled",
    } <= keys
    values = result["scanners"][0]["values"]
    assert values["default_min_stock"] == 1 and values["duplicate_window"] == 0

    await client.send_json(
        {
            "id": 2,
            "type": "scan2list/set_settings",
            "entry_id": entry.entry_id,
            "values": {
                "pantry_enabled": True,
                "default_min_stock": 3,
                "announce_entity": "notify.kuche_echo_speak",
                "scanner_storage": "freezer",
            },
        }
    )
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    assert entry.options["pantry_enabled"] is True
    assert entry.options["default_min_stock"] == 3
    assert entry.options["scanner_storage"] == "freezer"
    assert hass.states.get("select.kuche_scan_mode") is not None  # pantry now on

    for bad in (
        {"announce_entity": "light.kitchen"},
        {"default_min_stock": 500},
        {"todo_entity": ""},
        {"unknown": 1},
        {"scanner_storage": "garage"},
    ):
        await client.send_json(
            {
                "id": 3,
                "type": "scan2list/set_settings",
                "entry_id": entry.entry_id,
                "values": bad,
            }
        )
        assert not (await client.receive_json())["success"], bad


async def test_quantity_codes_two_to_ten() -> None:
    from custom_components.scan2list.const import ACTION_LABELS, QUANTITY_CODES

    assert [QUANTITY_CODES[f"S2L-QTY-{n}"] for n in range(2, 11)] == list(range(2, 11))
    assert QUANTITY_CODES["S2L-QTY-12"] == 12
    assert ACTION_LABELS["S2L-QTY-7"] == "qty7"


async def test_history_cancel_old_booking(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, "S2L-QTY-3")
    await _scan(hass, MILK)  # +3
    await _scan(hass, "S2L-CONSUME")
    await _scan(hass, MILK)  # -1
    history = _db(hass).history
    assert [h["kind"] for h in history] == ["out", "in"]
    assert history[1]["qty"] == 3 and _db(hass).get(MILK)["stock"] == 2
    # cancel the older booking (the wrongly scanned restock), not the last one
    await hass.services.async_call(
        "scan2list", "undo_scan", {"id": history[1]["id"]}, blocking=True
    )
    assert _db(hass).get(MILK)["stock"] == 0
    assert _db(hass).history[1]["undone"] is True
    # cancelling twice is refused
    import pytest
    from homeassistant.exceptions import ServiceValidationError

    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            "scan2list", "undo_scan", {"id": history[1]["id"]}, blocking=True
        )
