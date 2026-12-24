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
