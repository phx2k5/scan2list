# ruff: noqa: F811, RUF100
"""Speakable pantry report and first-time restock."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant

from custom_components.scan2list.report import build_report

from .test_integration import _setup
from .test_v02 import MILK, _call, milk  # noqa: F401

NOW = datetime.now(UTC)
PRODUCTS = {
    "1": {"name": "Milch 3,8%", "stock": 3, "category": "dairy"},
    "2": {"name": "H-Milch", "stock": 2, "category": "dairy"},
    "3": {"name": "Butter", "stock": 1, "min_stock": 2, "category": "dairy"},
    "4": {
        "name": "Hackfleisch",
        "stock": 1,
        "category": "meat_fish",
        "stocked_at": (NOW - timedelta(days=2)).isoformat(),
    },
    "5": {"name": "Spülmittel", "stock": 0, "category": "household"},
    "9": {"alias_of": "1"},
}


def test_product_sum_by_name_part() -> None:
    text, count = build_report(PRODUCTS, "product", "de", 1, product="milch")
    assert count == 2
    assert "insgesamt 5" in text
    one, count = build_report(PRODUCTS, "product", "de", 1, product="butter")
    assert one == "Butter: 1 Stück." and count == 1
    none, count = build_report(PRODUCTS, "product", "de", 1, product="käse")
    assert count == 0 and "käse" in none


def test_summary_low_expiring() -> None:
    text, count = build_report(PRODUCTS, "summary", "de", 1)
    assert count == 4 and "4 Produkte" in text
    assert "Bald leer: Butter, Spülmittel" in text
    _, n = build_report(PRODUCTS, "low", "de", 1)
    assert n == 2
    soon, n = build_report(PRODUCTS, "expiring", "de", 1)
    assert n == 1 and "Hackfleisch" in soon
    short, _ = build_report(PRODUCTS, "low", "de", 1, limit=1)
    assert "weitere" in short
    assert build_report({}, "summary", "en", 1)[0].startswith("Nothing")


async def test_report_service_and_restock_creates_stock(
    hass: HomeAssistant,
    shopping_list,
    milk,  # noqa: F811
) -> None:
    await _setup(hass, pantry_enabled=True)
    # first capture in restock mode puts a new product into the pantry
    await _call(hass, "scan", {"barcode": MILK, "mode": "restock"}, response=True)
    await _call(hass, "scan", {"barcode": MILK, "mode": "restock"}, response=True)
    assert hass.data["scan2list"].db.get(MILK)["stock"] == 2
    hass.config.language = "de"
    res = await _call(
        hass, "pantry_report", {"what": "product", "product": "milch"}, response=True
    )
    assert res["text"] == "Milch: 2 Stück."


async def test_next_scan_quantity(hass: HomeAssistant, shopping_list, milk) -> None:  # noqa: F811
    await _setup(hass, pantry_enabled=True)
    await _call(hass, "set_quantity", {"quantity": 6})
    assert hass.states.get("number.kuche_next_scan_quantity").state == "6"
    res = await _call(hass, "scan", {"barcode": MILK, "mode": "restock"}, response=True)
    assert res["quantity"] == 6
    assert hass.data["scan2list"].db.get(MILK)["stock"] == 6
    # back to 1 after one scan
    assert hass.states.get("number.kuche_next_scan_quantity").state == "1"
    await _call(hass, "scan", {"barcode": MILK, "mode": "restock"}, response=True)
    assert hass.data["scan2list"].db.get(MILK)["stock"] == 7
    await _call(hass, "set_quantity", {"quantity": 3})
    await _call(hass, "scan", {"barcode": MILK}, response=True)
    assert hass.data["scan2list"].db.get(MILK)["stock"] == 4
