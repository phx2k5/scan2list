# ruff: noqa: F811, RUF100
"""Regression tests for bookings, undo and spoken texts."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

from .test_integration import TODO, _items, _scan, _setup
from .test_v02 import MILK, _call, milk  # noqa: F401


def _db(hass: HomeAssistant):
    return hass.data["scan2list"].db


def _stock(hass: HomeAssistant) -> int:
    return _db(hass).get(MILK)["stock"]


async def test_consume_below_minimum_is_one_booking(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, MILK)
    await _scan(hass, "S2L-CONSUME")
    await _scan(hass, MILK)  # stock 0 < min 1 -> on the list
    assert await _items(hass) == ["Milch"]
    history = _db(hass).history
    assert [h["kind"] for h in history] == ["out", "in"]
    assert history[0]["list_added"] == "Milch"
    await _call(hass, "undo_scan", {"id": history[0]["id"]})
    assert _stock(hass) == 1 and await _items(hass) == []


async def test_cancel_old_purchase_keeps_older_batch(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    old = (datetime.now(UTC) - timedelta(days=5)).isoformat()
    await _scan(hass, "S2L-RESTOCK")
    with patch("custom_components.scan2list.batches._now", return_value=old):
        await _scan(hass, MILK)
    await _scan(hass, "S2L-QTY-2")
    await _scan(hass, MILK)
    await _scan(hass, "S2L-QTY-6")
    await _scan(hass, MILK)
    two = _db(hass).history[1]
    await _call(hass, "undo_scan", {"id": two["id"]})
    rows = _db(hass).get(MILK)["batches"]
    assert sum(b["qty"] for b in rows) == 7
    assert rows[0]["at"] == old and rows[0]["qty"] == 1


async def test_undo_restock_reopens_ticked_item(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    await hass.services.async_call(
        "todo", "add_item", {"entity_id": TODO, "item": "Milch"}, blocking=True
    )
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, MILK)
    assert await _items(hass) == []
    await _scan(hass, "S2L-UNDO")
    assert await _items(hass) == ["Milch"] and _stock(hass) == 0


async def test_restock_ticks_off_quantity_entry(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    await hass.services.async_call(
        "todo", "add_item", {"entity_id": TODO, "item": "6 x Milch"}, blocking=True
    )
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, "S2L-QTY-6")
    await _scan(hass, MILK)
    assert await _items(hass) == []


async def test_failed_list_add_books_nothing(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0, default_min_stock=2)
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, "S2L-QTY-2")
    await _scan(hass, MILK)
    await _scan(hass, "S2L-CONSUME")

    def fail(call):
        raise HomeAssistantError("offline")

    hass.services.async_register("todo", "add_item", fail)
    res = await _scan(hass, MILK)
    assert res["result"] == "error"
    assert _stock(hass) == 2


async def test_report_low_ignores_zero_minimum(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0, default_min_stock=0)
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, MILK)
    await _scan(hass, "S2L-CONSUME")
    await _scan(hass, MILK)
    result = await _call(hass, "pantry_report", {"what": "low"}, True)
    assert result["count"] == 0


async def test_expiring_speaks_partial_quantity(
    hass: HomeAssistant, shopping_list, milk
) -> None:
    hass.config.language = "de"
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    old = (datetime.now(UTC) - timedelta(days=19)).isoformat()
    await _scan(hass, "S2L-RESTOCK")
    with patch("custom_components.scan2list.batches._now", return_value=old):
        await _scan(hass, MILK)
    _db(hass).set_shelf_days(MILK, 18)
    await _scan(hass, "S2L-QTY-6")
    await _scan(hass, MILK)
    result = await _call(hass, "pantry_report", {"what": "expiring"}, True)
    assert "1 von 7 Milch überfällig" in result["text"]


async def test_opened_and_thaw(hass: HomeAssistant, shopping_list, milk) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, MILK)
    await _call(hass, "set_opened", {"barcode": MILK})
    assert _db(hass).get(MILK)["opened"]
    await _call(hass, "set_opened", {"barcode": MILK, "opened": False})
    assert "opened" not in _db(hass).get(MILK)
    await _call(hass, "set_opened", {"barcode": MILK})
    await _scan(hass, "S2L-CONSUME")
    await _scan(hass, MILK)  # used up -> no longer opened
    assert "opened" not in _db(hass).get(MILK)
    with pytest.raises(ServiceValidationError):
        await _call(hass, "thaw", {"barcode": MILK})
    await _scan(hass, "S2L-RESTOCK")
    await _scan(hass, MILK)
    await _call(hass, "set_storage", {"barcode": MILK, "storage": "freezer"})
    assert _db(hass).get(MILK)["batches"][-1]["storage"] == "freezer"
    await _call(hass, "thaw", {"barcode": MILK})
    assert _db(hass).get(MILK)["batches"][-1]["storage"] == "fridge"
