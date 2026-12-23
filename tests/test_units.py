"""Tests without Home Assistant."""

from datetime import UTC

from custom_components.scan2list.api import extract_product
from custom_components.scan2list.barcode import is_gtin, normalize
from custom_components.scan2list.keyboard import KeyBuffer
from custom_components.scan2list.processor import build_item_name

# evdev codes for "4006381333931" + Enter
DIGIT = {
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


def keys(code: str) -> list[int]:
    return [DIGIT[c] for c in code]


def test_gtin() -> None:
    assert is_gtin("4006381333931")
    assert is_gtin("96385074")
    assert not is_gtin("4006381333932")
    assert not is_gtin("ABC")
    assert normalize(" 40 06x ") == "4006X"


def test_key_buffer_enter_and_devices() -> None:
    now = [0.0]
    got: list[tuple[str, str]] = []
    buf = KeyBuffer(lambda c, d: got.append((c, d)), timeout=0.5, clock=lambda: now[0])
    for k in keys("4006381333931"):
        buf.feed("a", k)
        buf.feed("b", DIGIT["1"])  # interleaved second scanner
        now[0] += 0.01
    buf.feed("a", 28)
    buf.feed("b", 96)
    assert got == [("4006381333931", "a"), ("1" * 13, "b")]


def test_key_buffer_timeout_and_short_input() -> None:
    now = [0.0]
    got: list[str] = []
    buf = KeyBuffer(lambda c, d: got.append(c), timeout=0.5, clock=lambda: now[0])
    for k in keys("12"):
        buf.feed("a", k)
    now[0] = 2.0
    for k in keys("96385074"):
        buf.feed("a", k)
    assert got == []  # "12" too short, second code has no Enter yet
    now[0] = 3.0
    buf.flush_stale()
    assert got == ["96385074"]


def test_extract_product_language() -> None:
    product = {
        "product_name": "Milk",
        "product_name_de": "Milch",
        "brands": "Weihenstephan, Müller",
    }
    info = extract_product("1", "openfoodfacts", product, "de")
    assert info.name == "Milch"
    assert info.brand == "Weihenstephan"
    assert extract_product("1", "x", {"brands": "A"}, "de") is None


def test_build_item_name() -> None:
    assert build_item_name("Milch", "Weihenstephan", True) == "Weihenstephan Milch"
    assert build_item_name("Milch", "Weihenstephan", False) == "Milch"
    assert build_item_name("Nutella Creme", "Nutella", True) == "Nutella Creme"


def test_auto_backup(tmp_path) -> None:
    from datetime import datetime, timedelta

    from custom_components.scan2list import backup

    now = datetime(2026, 1, 1, tzinfo=UTC)
    products = {"1": {"name": "A"}}
    assert backup.auto_backup({}, tmp_path, 1, now) is None
    first = backup.auto_backup(products, tmp_path, 1, now)
    assert first and first.exists()
    # too recent: skipped, unless forced
    assert backup.auto_backup(products, tmp_path, 1, now + timedelta(days=1)) is None
    forced = backup.auto_backup(
        products, tmp_path, 1, now + timedelta(seconds=5), force=True, tag="_x"
    )
    assert forced and forced.name.endswith("_x.json")
    # only the newest `keep` files remain
    for i in range(1, 6):
        backup.auto_backup(
            products, tmp_path, 1, now + timedelta(days=10 * i), keep=3, force=True
        )
    assert len(list(tmp_path.glob("scan2list_*.json"))) == 3
