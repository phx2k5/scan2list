# ruff: noqa: F811, RUF100
"""Shelf-life estimate, expiring warning and hold-time learning."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.scan2list import shelf_life as sl

from .test_integration import _scan, _setup
from .test_v02 import MILK, _call, milk  # noqa: F401


def test_estimates() -> None:
    assert sl.estimate_days("dairy", "Joghurt Natur") == 18
    assert sl.estimate_days("dairy", "H-Milch 1,5%") == 120
    assert sl.estimate_days("meat_fish", "Hackfleisch") == 2
    assert sl.estimate_days("household", "Spülmittel") == 730
    assert sl.estimate_days(None, "Irgendwas") == 90
    assert sl.shelf_days({"shelf_days": 10, "category": "dairy"}) == 10


def test_expiring_window() -> None:
    now = datetime(2026, 1, 20, tzinfo=UTC)
    item = {
        "stock": 1,
        "category": "dairy",
        "name": "Quark",
        "stocked_at": (now - timedelta(days=16)).isoformat(),
    }
    assert sl.days_left(item, now) == 2
    assert sl.is_expiring(item, now)
    fresh = {**item, "stocked_at": (now - timedelta(days=2)).isoformat()}
    assert not sl.is_expiring(fresh, now)
    assert sl.days_left({**item, "stock": 0}, now) is None


async def test_age_tracking_and_sensor(
    hass: HomeAssistant, shopping_list, milk
) -> None:  # noqa: F811
    await _setup(hass, pantry_enabled=True)
    await _scan(hass, MILK)
    db = hass.data["scan2list"].db
    await _call(hass, "set_stock", {"barcode": MILK, "stock": 1})
    item = db.get(MILK)
    assert item["stocked_at"]
    await _call(
        hass, "set_product", {"barcode": MILK, "name": "Milch", "shelf_days": 1}
    )
    assert db.get(MILK)["shelf_days"] == 1
    # age it two days: the sensor lists it as expiring
    item["stocked_at"] = (datetime.now(UTC) - timedelta(days=2)).isoformat()
    state_before = hass.states.get("sensor.kuche_expiring_soon_estimate")
    assert state_before is not None
    await _call(hass, "set_stock", {"barcode": MILK, "stock": 0})
    assert db.get(MILK)["hold_days"] == [2]
    assert not db.get(MILK).get("stocked_at")


def test_freezer_estimates() -> None:
    assert sl.estimate_days("meat_fish", "Hackfleisch", "freezer") == 90
    assert sl.estimate_days("meat_fish", "Hackfleisch", "fridge") == 2
    assert sl.storage_of({"category": "meat_fish"}) == "fridge"
    assert sl.storage_of({"category": "meat_fish", "storage": "freezer"}) == "freezer"
    assert sl.storage_of({"category": "pantry"}) == "pantry"


async def test_freezing_restarts_clock(
    hass: HomeAssistant, shopping_list, milk
) -> None:  # noqa: F811
    await _setup(hass, pantry_enabled=True)
    await _scan(hass, MILK)
    db = hass.data["scan2list"].db
    await _call(hass, "set_stock", {"barcode": MILK, "stock": 1})
    db.get(MILK)["stocked_at"] = (datetime.now(UTC) - timedelta(days=30)).isoformat()
    assert sl.days_left(db.get(MILK)) < 0
    await _call(hass, "set_storage", {"barcode": MILK, "storage": "freezer"})
    assert db.get(MILK)["storage"] == "freezer"
    assert sl.days_left(db.get(MILK)) >= 85


async def test_scanner_storage_applies_on_restock(
    hass: HomeAssistant, shopping_list, milk
) -> None:  # noqa: F811
    await _setup(hass, pantry_enabled=True, scanner_storage="freezer")
    await _call(hass, "scan", {"barcode": MILK, "mode": "restock"}, response=True)
    item = hass.data["scan2list"].db.get(MILK)
    assert item["storage"] == "freezer"
    assert item["stock"] == 1 and item["stocked_at"]


def test_ai_shelf_priority_and_buffer() -> None:
    item = {"category": "dairy", "name": "Quark", "ai_shelf": {"fridge": 20}}
    assert sl.shelf_source(item) == "ai"
    assert sl.shelf_days(item) == 18  # 20 days minus 10 %
    assert sl.shelf_days({**item, "shelf_days": 30}) == 30
    assert sl.shelf_source({**item, "shelf_days": 30}) == "manual"
    # AI value belongs to its storage; freezing falls back to the table
    frozen = {**item, "storage": "freezer"}
    assert sl.shelf_source(frozen) == "estimate"


async def test_ai_shelf_asked_once_per_storage(
    hass: HomeAssistant, shopping_list, milk
) -> None:  # noqa: F811
    from homeassistant.core import SupportsResponse

    calls = []

    async def generate(call):
        calls.append(call)
        return {"data": {"days": 10}}

    hass.services.async_register(
        "ai_task", "generate_data", generate, supports_response=SupportsResponse.ONLY
    )
    await _setup(hass, pantry_enabled=True, ai_task_entity="ai_task.gemini")
    db = hass.data["scan2list"].db
    await _call(hass, "scan", {"barcode": MILK, "mode": "restock"}, response=True)
    await hass.async_block_till_done(wait_background_tasks=True)
    shelf_calls = [c for c in calls if c.data["task_name"] == "Scan2List shelf life"]
    assert len(shelf_calls) == 1
    assert db.get(MILK)["ai_shelf"] == {"fridge": 10}
    assert sl.shelf_days(db.get(MILK)) == 9
    await _call(hass, "scan", {"barcode": MILK, "mode": "restock"}, response=True)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len([c for c in calls if c.data["task_name"] == "Scan2List shelf life"]) == 1
    # a new storage is asked once more
    await _call(hass, "set_storage", {"barcode": MILK, "storage": "freezer"})
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len([c for c in calls if c.data["task_name"] == "Scan2List shelf life"]) == 2
    assert db.get(MILK)["ai_shelf"] == {"fridge": 10, "freezer": 10}


def test_keyword_matching_uses_word_ends() -> None:
    assert sl.estimate_days("dairy", "Milchreis", "fridge") == 21
    assert sl.estimate_days("dairy", "Buttermilch", "fridge") == 14
    assert sl.estimate_days("pantry", "Erdnussbutter", "pantry") == 365
    assert sl.estimate_days("snacks_sweets", "Reiswaffeln", "pantry") == 180
    assert sl.estimate_days("meat_fish", "Zwiebelmett", "fridge") == 2
    assert sl.estimate_days("drinks", "Apfelsaft", "pantry") == 180
    assert sl.estimate_days("meat_fish", "Thunfisch in Öl", "fridge") == 540
    assert sl.estimate_days("pantry", "Basmati Reis", "pantry") == 540


async def test_undo_restores_real_stock(hass: HomeAssistant, shopping_list, milk) -> None:
    await _setup(hass, pantry_enabled=True, duplicate_window=0)
    await _call(hass, "scan", {"barcode": MILK, "mode": "restock"}, response=True)
    await _call(hass, "scan", {"barcode": MILK, "mode": "restock"}, response=True)
    assert hass.data["scan2list"].db.get(MILK)["stock"] == 2
    await _call(hass, "set_quantity", {"quantity": 6})
    await _call(hass, "scan", {"barcode": MILK}, response=True)  # only 2 can be used
    assert hass.data["scan2list"].db.get(MILK)["stock"] == 0
    res = await _call(hass, "scan", {"barcode": "S2L-UNDO"}, response=True)
    assert res["result"] == "undone"
    assert hass.data["scan2list"].db.get(MILK)["stock"] == 2
