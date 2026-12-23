"""Tests for 0.2: notifications, sound, import/export, pantry."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components import persistent_notification
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.scan2list.const import (
    DOMAIN,
    FRONTEND_URL,
    PANEL_COMPONENT,
    PANEL_ENTRY_URL,
    VERSION,
)

from .test_integration import OFF, TODO, _items, _scan, _setup

MILK = "4006381333931"


@pytest.fixture
def milk(aioclient_mock) -> None:
    """Open Food Facts knows milk."""
    aioclient_mock.get(
        OFF.format(MILK),
        json={"status": 1, "product": {"product_name": "Milch"}},
    )


async def _call(hass: HomeAssistant, service: str, data: dict, response: bool = False):
    return await hass.services.async_call(
        DOMAIN, service, data, blocking=True, return_response=response
    )


async def test_config_flow_sections(hass: HomeAssistant, shopping_list) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "name": "Vorrat",
            "input": "manual",
            "todo_entity": TODO,
            "sources": ["openfoodfacts"],
            "duplicate_window": 5,
            "skip_if_on_list": True,
            "include_brand": False,
            "unknown_mode": "add_placeholder",
            "feedback": {
                "notify_targets": ["notify.mobile_app_handy"],
                "persistent_notification": False,
                "media_player": "media_player.kueche",
            },
            "pantry": {
                "pantry_enabled": True,
                "complete_on_restock": True,
                "default_min_stock": 2.0,
            },
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    data = result["data"]
    assert data["pantry_enabled"] is True
    assert data["default_min_stock"] == 2
    assert data["notify_targets"] == ["notify.mobile_app_handy"]
    assert data["media_player"] == "media_player.kueche"
    assert data["sound_ok"] is None
    assert "feedback" not in data
    await hass.async_block_till_done()
    assert hass.states.get("select.vorrat_scan_mode").state == "consume"


async def test_unknown_notifies_and_sound(
    hass: HomeAssistant,
    shopping_list,
    aioclient_mock,
) -> None:
    aioclient_mock.get(OFF.format("96385074"), json={"status": 0})
    notify = async_mock_service(hass, "notify", "mobile_app_handy")
    play = async_mock_service(hass, "media_player", "play_media")
    hass.config.language = "de"
    await _setup(
        hass,
        sources=["openfoodfacts"],
        notify_targets=["notify.mobile_app_handy"],
        media_player="media_player.kueche",
    )
    res = await _scan(hass, "96385074")
    await hass.async_block_till_done()
    assert res["result"] == "added"
    assert "96385074" in notify[0].data["message"]
    assert play[0].data["entity_id"] == "media_player.kueche"
    assert play[0].data["media_content_id"].endswith("/scan2list/sounds/unknown.wav")
    notes = persistent_notification._async_get_or_create_notifications(hass)
    assert "96385074" in notes["scan2list_96385074"]["message"]


async def test_custom_sound(hass: HomeAssistant, shopping_list, milk) -> None:
    play = async_mock_service(hass, "media_player", "play_media")
    await _setup(
        hass,
        media_player="media_player.kueche",
        sound_ok="media-source://media_source/local/ok.mp3",
    )
    await _scan(hass, MILK)
    await hass.async_block_till_done()
    assert (
        play[0].data["media_content_id"] == "media-source://media_source/local/ok.mp3"
    )


async def test_pantry_consume_and_restock(
    hass: HomeAssistant,
    shopping_list,
    milk,
) -> None:
    await _setup(hass, pantry_enabled=True, default_min_stock=1)
    processor = hass.config_entries.async_entries(DOMAIN)[0].runtime_data

    # Untracked product behaves like 0.1
    res = await _scan(hass, MILK)
    assert res["result"] == "added"
    assert await _items(hass) == ["Milch"]

    # Restock 3 quickly: no duplicate guard, ticks the item off
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": "select.kuche_scan_mode", "option": "restock"},
        blocking=True,
    )
    assert processor.mode == "restock"
    for _ in range(3):
        res = await _scan(hass, MILK)
    assert res["result"] == "restocked"
    assert res["stock"] == 3
    assert await _items(hass) == []
    assert hass.states.get("sensor.kuche_pantry").state == "1"

    # Consume: 3 -> 2 -> 1 stay in stock, 1 -> 0 goes on the list
    processor.mode = "consume"
    results = []
    for _ in range(3):
        processor._last_scan.clear()
        results.append((await _scan(hass, MILK))["result"])
    assert results == ["in_stock", "in_stock", "added"]
    assert await _items(hass) == ["Milch"]
    state = hass.states.get("sensor.kuche_pantry")
    assert state.state == "0"
    assert state.attributes["low_stock"] == ["Milch"]


async def test_set_stock_min(hass: HomeAssistant, shopping_list, milk) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    await _call(hass, "set_stock", {"barcode": MILK, "stock": 4, "min_stock": 3})
    assert (await _scan(hass, MILK))["result"] == "in_stock"  # 3 left
    assert (await _scan(hass, MILK))["result"] == "added"  # 2 < 3
    with pytest.raises(ServiceValidationError):
        await _call(hass, "set_stock", {"barcode": MILK})


async def test_export_import(hass: HomeAssistant, shopping_list, tmp_path) -> None:
    await _setup(hass)
    await _call(hass, "set_product", {"barcode": "111111", "name": "Hafermilch"})
    await _call(hass, "set_stock", {"barcode": "111111", "stock": 2})

    res = await _call(hass, "export_products", {"path": "backup/p.json"}, True)
    path = Path(res["path"])
    assert res["count"] == 1
    data = json.loads(path.read_text())
    assert data["products"]["111111"]["name"] == "Hafermilch"

    res = await _call(hass, "export_products", {"path": "p.csv"}, True)
    assert "Hafermilch" in Path(res["path"]).read_text(encoding="utf-8-sig")

    csv_file = Path(hass.config.path("mine.csv"))
    csv_file.write_text(
        "barcode;name;brand;stock\n222222;Brot;Harry;1\n", encoding="utf-8"
    )
    res = await _call(hass, "import_products", {"path": "mine.csv"}, True)
    assert res["count"] == 1
    db = hass.data[DOMAIN].db
    assert db.get("222222")["name"] == "Brot"
    assert db.get("222222")["manual"] is True
    assert db.get("111111") is not None  # merged

    res = await _call(
        hass, "import_products", {"path": "backup/p.json", "replace": True}, True
    )
    assert db.get("222222") is None
    assert db.get("111111")["stock"] == 2

    with pytest.raises(ServiceValidationError):
        await _call(hass, "export_products", {"path": "/etc/passwd"}, True)
    with pytest.raises(ServiceValidationError):
        await _call(hass, "import_products", {"path": "missing.json"}, True)


async def test_card_served(
    hass: HomeAssistant, shopping_list, hass_client_no_auth
) -> None:
    await _setup(hass)
    client = await hass_client_no_auth()
    resp = await client.get("/scan2list/scan2list-card.js")
    assert resp.status == 200
    assert "scan2list-card" in await resp.text()
    resp = await client.get("/scan2list/scan2list-shopping-card.js")
    assert resp.status == 200
    assert "scan2list-shopping-card" in await resp.text()
    resp = await client.get("/scan2list/scan2list-panel.js")
    assert resp.status == 200
    assert "scan2list-panel" in await resp.text()
    resp = await client.get("/scan2list/scan2list-ean-decoder.js")
    assert resp.status == 200
    assert "Scan2ListEan" in await resp.text()
    entry = await client.get(PANEL_ENTRY_URL)
    assert entry.status == 200
    assert 'import "./scan2list-panel.js"' in await entry.text()
    for filename in (
        "scan2list-panel.js",
        "scan2list-card.js",
        "scan2list-shopping-card.js",
    ):
        resp = await client.get(f"{FRONTEND_URL}/{filename}")
        assert resp.status == 200
    resp = await client.get(f"{FRONTEND_URL}/scan2list-panel.js")
    body = await resp.text()
    assert PANEL_COMPONENT in body
    assert 'data-tab="scan"' in body
    assert 'data-tab="shopping"' in body
    assert 'data-tab="products"' in body
    resp = await client.get("/scan2list/sounds/ok.wav")
    assert resp.status == 200


async def test_panel_and_ws(
    hass: HomeAssistant, shopping_list, hass_ws_client, milk
) -> None:
    from homeassistant.components.frontend import DATA_PANELS

    entry = await _setup(hass, pantry_enabled=True)
    assert "scan2list" in hass.data[DATA_PANELS]
    assert hass.data[DATA_PANELS]["scan2list"].sidebar_title == "Scan2List"
    panel_config = hass.data[DATA_PANELS]["scan2list"].config
    assert panel_config["_panel_custom"]["name"] == PANEL_COMPONENT
    assert panel_config["_panel_custom"]["module_url"] == PANEL_ENTRY_URL
    assert panel_config["scan2list_version"] == VERSION

    await _scan(hass, MILK)
    await _call(hass, "set_stock", {"barcode": MILK, "stock": 2})
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "scan2list/products"})
    msg = await client.receive_json()
    assert msg["success"]
    result = msg["result"]
    assert result["default_min_stock"] == 1
    assert result["frontend_version"] == VERSION
    assert result["scanners"][0]["pantry"] is True
    assert result["scanners"][0]["todo_entity"] == TODO
    assert result["scanners"][0]["mode_entity"] == "select.kuche_scan_mode"
    product = next(p for p in result["products"] if p["barcode"] == MILK)
    assert product["name"] == "Milch"
    assert product["stock"] == 2
    assert "Milch" in product["shopping_names"]

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert "scan2list" not in hass.data[DATA_PANELS]


async def test_categories_and_aliases(
    hass: HomeAssistant, shopping_list, hass_ws_client, aioclient_mock
) -> None:
    aioclient_mock.get(
        OFF.format(MILK),
        json={
            "status": 1,
            "product": {
                "product_name": "Milch",
                "categories_tags": ["en:dairies", "en:milks"],
            },
        },
    )
    await _setup(hass, pantry_enabled=True)
    await _scan(hass, MILK)
    await _call(
        hass,
        "set_product",
        {"barcode": MILK, "name": "Milch", "category": "dairy", "location": "Keller"},
    )
    await _call(hass, "add_barcode", {"barcode": "4001111111111", "product": MILK})
    await _call(
        hass, "set_stock", {"barcode": "4001111111111", "stock": 3, "min_stock": 2}
    )

    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "scan2list/products"})
    result = (await client.receive_json())["result"]
    assert "dairy" in result["categories"]
    assert [p["barcode"] for p in result["products"]] == [MILK]
    product = result["products"][0]
    assert product["category"] == "dairy"
    assert product["location"] == "Keller"
    assert product["stock"] == 3
    assert set(product["barcodes"]) == {MILK, "4001111111111"}

    # a scan of the second barcode resolves to the same product
    scanned = await _scan(hass, "4001111111111")
    assert "Milch" in str(scanned)

    await _call(hass, "remove_barcode", {"barcode": "4001111111111"})
    with pytest.raises(ServiceValidationError):
        await _call(hass, "remove_barcode", {"barcode": "4001111111111"})
    with pytest.raises(ServiceValidationError):
        await _call(hass, "add_barcode", {"barcode": "4002222222222", "product": "999"})


def test_guess_category() -> None:
    from custom_components.scan2list.categories import guess_category

    assert guess_category("openfoodfacts", ["en:dairies"]) == "dairy"
    assert guess_category("openpetfoodfacts", None) == "pet"
    assert guess_category("openfoodfacts", None) in (None, "other")


async def test_shopping_card_native_todo_websocket(
    hass: HomeAssistant, shopping_list, hass_ws_client, milk
) -> None:
    """The card reads and completes actual HA to-do entries using their UID."""
    await _setup(hass)
    await _scan(hass, MILK)
    client = await hass_ws_client(hass)
    await client.send_json(
        {
            "id": 1,
            "type": "call_service",
            "domain": "todo",
            "service": "get_items",
            "service_data": {"entity_id": TODO, "status": ["needs_action"]},
            "return_response": True,
        }
    )
    msg = await client.receive_json()
    assert msg["success"]
    items = msg["result"]["response"][TODO]["items"]
    assert items[0]["summary"] == "Milch"
    await client.send_json(
        {
            "id": 2,
            "type": "call_service",
            "domain": "todo",
            "service": "update_item",
            "service_data": {
                "entity_id": TODO,
                "item": items[0]["uid"],
                "status": "completed",
            },
        }
    )
    assert (await client.receive_json())["success"]
    assert await _items(hass) == []


async def test_confirmed_learning_rule(
    hass: HomeAssistant, shopping_list, aioclient_mock
) -> None:
    await _setup(hass, sources=["openfoodfacts"], duplicate_window=0)
    await _call(
        hass,
        "set_product",
        {
            "barcode": "11111111",
            "name": "Power Tabs",
            "brand": "Acme",
            "category": "household",
            "category_rule": "Power Tabs",
        },
    )
    aioclient_mock.get(
        OFF.format("22222222"),
        json={
            "status": 1,
            "product": {"product_name": "Power Tabs XL"},
        },
    )
    assert (await _scan(hass, "22222222"))["category"] == "household"
    assert hass.data[DOMAIN].db.get("22222222")["category_source"] == "learned"
    with pytest.raises(ServiceValidationError):
        await _call(
            hass,
            "set_product",
            {
                "barcode": "11111111",
                "name": "Acme Power Tabs",
                "brand": "Acme",
                "category": "household",
                "category_rule": "Acme",
            },
        )
    # The existing rule is not changed by a failed request.
    assert hass.data[DOMAIN].db.get("11111111")["category_rule"] == "Power Tabs"
    await _call(
        hass,
        "set_product",
        {
            "barcode": "33333333",
            "name": "Power Tabs",
            "category": "drugstore",
            "category_rule": "Power Tabs",
        },
    )
    aioclient_mock.get(
        OFF.format("44444444"),
        json={
            "status": 1,
            "product": {"product_name": "Power Tabs Mini"},
        },
    )
    assert (await _scan(hass, "44444444"))["category"] is None
    await _call(
        hass,
        "set_product",
        {
            "barcode": "33333333",
            "name": "Power Tabs",
            "category_rule": "",
        },
    )
    assert hass.data[DOMAIN].db.get("33333333")["category_rule"] is None
    # A cached, previously uncategorized product can now learn on its next scan.
    assert (await _scan(hass, "44444444"))["category"] == "household"


async def test_optional_ai_category(
    hass: HomeAssistant, shopping_list, aioclient_mock
) -> None:
    import asyncio

    from homeassistant.core import SupportsResponse

    code = "12345670"
    aioclient_mock.get(
        OFF.format(code), json={"status": 1, "product": {"product_name": "Mystery"}}
    )
    calls = []
    release = asyncio.Event()

    async def generate(call):
        calls.append(call)
        await release.wait()
        return {"data": {"category": "household"}}

    hass.services.async_register(
        "ai_task", "generate_data", generate, supports_response=SupportsResponse.ONLY
    )
    await _setup(
        hass,
        sources=["openfoodfacts"],
        ai_task_entity="ai_task.local",
        duplicate_window=0,
    )
    # Shopping must not wait on the model.
    assert (await _scan(hass, code))["result"] == "added"
    assert await _items(hass) == ["Mystery"]
    assert hass.data[DOMAIN].db.get(code)["category"] is None
    await _scan(hass, code)
    release.set()
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(calls) == 1
    assert calls[0].data["entity_id"] == "ai_task.local"
    stored = hass.data[DOMAIN].db.get(code)
    assert stored["category"] == "household"
    assert stored["category_source"] == "ai"
    assert stored["ai_category_attempted"] is True


async def test_ai_cannot_override_manual_category(hass: HomeAssistant) -> None:
    from custom_components.scan2list.products import ProductDatabase

    db = ProductDatabase(hass)
    db.set_manual("12345670", "Mystery", None)
    original = db.mark_ai_attempt("12345670")
    assert original is not None
    assert db.mark_ai_attempt("12345670") is None
    assert not db.apply_ai_category("12345670", original, "Mystery", None, "invalid")
    db.set_details("12345670", "pet")
    assert not db.apply_ai_category("12345670", original, "Mystery", None, "household")
    assert db.get("12345670")["category"] == "pet"
    await db.async_save_now()


async def test_old_scan2list_panel_registration_is_replaced(hass, shopping_list):
    """The current panel wins over a stale registration of our own panel."""
    from homeassistant.components import panel_custom
    from homeassistant.components.frontend import DATA_PANELS, async_remove_panel

    from custom_components.scan2list import _async_register_panel

    await _setup(hass)
    async_remove_panel(hass, "scan2list")
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path="scan2list",
        webcomponent_name="scan2list-panel",
        sidebar_title="Scan2List",
        module_url="/scan2list/scan2list-panel.js?v=0.5.0",
    )
    await _async_register_panel(hass)
    config = hass.data[DATA_PANELS]["scan2list"].config
    assert config["_panel_custom"]["name"] == PANEL_COMPONENT
    assert config["_panel_custom"]["module_url"] == PANEL_ENTRY_URL
    assert config["scan2list_version"] == VERSION
    await _async_register_panel(hass)
    assert hass.data[DATA_PANELS]["scan2list"].config == config


async def test_options_flow_sections_prefilled_and_saveable(
    hass: HomeAssistant, shopping_list
) -> None:
    """Older entries lack the pantry values: no required field in a section."""
    from homeassistant.data_entry_flow import section as ha_section

    entry = await _setup(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    for key, val in result["data_schema"].schema.items():
        if isinstance(val, ha_section):
            assert not [k for k in val.schema.schema if isinstance(k, vol.Required)], key
    user_input = {
        "todo_entity": TODO,
        "sources": ["openfoodfacts"],
        "duplicate_window": 5,
        "skip_if_on_list": True,
        "include_brand": False,
        "unknown_mode": "add_placeholder",
        "feedback": {},
        "pantry": {"pantry_enabled": True},
    }
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"]["pantry_enabled"] is True
    assert result["data"]["scanner_storage"] is None
    # untouched section: everything still works with defaults
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {**user_input, "pantry": {}, "feedback": {}}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
