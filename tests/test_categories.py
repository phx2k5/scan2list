"""Regression cases for shopping categories and local decisions."""

import pytest

from custom_components.scan2list.api import extract_product
from custom_components.scan2list.backup import dump, load
from custom_components.scan2list.categories import classify_category
from custom_components.scan2list.const import DOMAIN

from .test_integration import _setup


@pytest.mark.parametrize(
    ("source", "tags", "name", "expected"),
    [
        ("openfoodfacts", ["en:dairies", "en:milks"], "Milk", "dairy"),
        (
            "openfoodfacts",
            ["en:vegetables", "en:frozen-vegetables"],
            "Erbsen",
            "frozen",
        ),
        (
            "openfoodfacts",
            ["en:dairies", "en:chocolates"],
            "Milk chocolate",
            "snacks_sweets",
        ),
        ("openfoodfacts", ["en:vegetables", "en:canned-vegetables"], "Peas", "pantry"),
        ("openfoodfacts", ["en:breakfast-cereals"], "Müsli", "pantry"),
        ("openfoodfacts", ["en:unknown"], "Unbekannt", None),
        ("openfoodfacts", ["en:tea-cakes"], "Mystery", None),
        ("openfoodfacts", ["en:dairies", "en:meats"], "Mystery", None),
        ("openproductsfacts", [], "Balea Zahnpasta", "drugstore"),
        ("openproductsfacts", [], "Frosch Spülmittel", "household"),
        ("openproductsfacts", [], "Cat litter", "pet"),
        ("openproductsfacts", [], "USB cable", None),
        ("openproductsfacts", [], "Frosch", None),
        ("openfoodfacts", [], "Erdnussbutter", "pantry"),
        ("openfoodfacts", [], "Hafermilch", "drinks"),
        ("openbeautyfacts", [], "Mystery", "drugstore"),
        ("openbeautyfacts", [], "Body Milk", "drugstore"),
        ("openpetfoodfacts", [], "Chicken", "pet"),
        ("openpetfoodfacts", [], "Mystery", "pet"),
    ],
)
def test_local_classification(source, tags, name, expected):
    assert classify_category(source, tags, name).category == expected


def test_generic_name_used():
    result = extract_product(
        "1234",
        "openproductsfacts",
        {
            "product_name": "Ultra",
            "generic_name_de": "Waschmittel",
        },
        "de",
    )
    assert result.category == "household"
    assert result.category_source == "keywords"


async def test_manual_category_preserved(hass, shopping_list, tmp_path):
    await _setup(hass)
    db = hass.data[DOMAIN].db
    db.remember("1111", "Milk", None, "openfoodfacts", "dairy", "taxonomy")
    db.set_details("1111", "other")
    db.remember("1111", "Milk", None, "openfoodfacts", "dairy", "taxonomy")
    assert db.get("1111")["category"] == "other"
    db.set_details("1111", "")
    db.touch("1111")
    assert db.get("1111")["category"] is None
    assert db.get("1111")["category_locked"] is True
    for extension in ("json", "csv"):
        path = tmp_path / f"products.{extension}"
        dump(db.products, path, 1)
        db.import_products(load(path), replace=True)
        assert db.get("1111")["category"] is None
        assert db.get("1111")["category_locked"] is True
        assert db.get("1111")["category_source"] == "manual"


async def test_backfill_and_legacy_preservation(hass, shopping_list):
    await _setup(hass)
    db = hass.data[DOMAIN].db
    db.import_products(
        {
            "1111": {"name": "Zahnpasta"},
            "2222": {"name": "Milch", "category": "other"},
        },
        replace=True,
    )
    assert db.touch("1111")["category"] == "drugstore"
    assert db.touch("2222")["category"] == "other"


async def test_alias_merge_and_invalid_import(hass, shopping_list):
    await _setup(hass)
    db = hass.data[DOMAIN].db
    db.set_manual("1111", "Milk", None)
    db.set_manual("2222", "Milk", None)
    db.add_alias("3333", "2222")
    db.add_alias("2222", "1111")
    assert db.resolve("3333") == "1111"
    assert set(db.barcodes_of("1111")) == {"1111", "2222", "3333"}
    with pytest.raises(ValueError):
        db.import_products({"4444": {"alias_of": "5555"}}, replace=False)
    assert db.get("4444") is None
    assert db.resolve("3333") == "1111"
