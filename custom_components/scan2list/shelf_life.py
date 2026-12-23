"""Rough shelf-life estimates per category, own table (no external data).

Values are typical days a sealed product keeps once bought and stored as usual.
They are estimates, not the printed best-before date. A per-product value the
user sets always wins.
"""

from __future__ import annotations

from datetime import UTC, datetime
from statistics import median
from typing import Any

DEFAULT_DAYS: dict[str, int] = {
    "dairy": 14,
    "meat_fish": 5,
    "fruit_veg": 7,
    "bakery": 4,
    "drinks": 180,
    "snacks_sweets": 180,
    "frozen": 180,
    "pantry": 365,
    "household": 730,
    "drugstore": 730,
    "pet": 365,
    "other": 90,
}

# Typical days in the freezer (quality, not safety) per category and keyword.
FREEZER_DAYS: dict[str, int] = {
    "dairy": 90,
    "meat_fish": 150,
    "fruit_veg": 270,
    "bakery": 90,
    "drinks": 180,
    "snacks_sweets": 180,
    "frozen": 270,
    "pantry": 180,
    "household": 730,
    "drugstore": 730,
    "pet": 180,
    "other": 180,
}
_FREEZER_KEYWORDS: tuple[tuple[tuple[str, ...], int], ...] = (
    (("hack", "gehackt", "geschnetzelt"), 90),
    (("lachs", "fisch", "forelle", "garnelen"), 120),
    (("brot", "brötchen", "toast"), 90),
)
STORAGE_DEFAULT: dict[str, str] = {
    "dairy": "fridge",
    "meat_fish": "fridge",
    "fruit_veg": "fridge",
    "frozen": "freezer",
}

# (keywords in the product name, days); first match wins, checked before category.
_KEYWORDS: tuple[tuple[tuple[str, ...], int], ...] = (
    (("h-milch", "haltbare milch", "uht"), 120),
    (("hartkäse", "parmesan", "grana", "bergkäse", "gouda am stück"), 60),
    (("joghurt", "yoghurt", "quark", "skyr"), 18),
    (("sahne", "schmand", "creme fraiche", "crème fraîche"), 14),
    (("frischkäse",), 21),
    (("butter",), 60),
    (("eier",), 28),
    (("hack", "gehackt", "geschnetzelt"), 2),
    (("salami", "hartwurst", "landjäger", "kabanos"), 45),
    (("schinken", "aufschnitt", "wurst", "leberkäse"), 7),
    (("lachs", "fisch", "forelle", "garnelen"), 3),
    (("salat", "spinat", "pilze", "champignons", "beeren", "erdbeer"), 4),
    (("banane", "tomate", "gurke", "paprika", "zucchini"), 6),
    (("kartoffel", "zwiebel", "knoblauch", "karotte", "möhre", "apfel"), 30),
    (("brot", "brötchen", "toast", "kuchen"), 5),
    (
        ("konserve", "dose", "passierte", "nudeln", "reis", "mehl", "zucker", "linsen"),
        540,
    ),
)


def storage_of(item: dict[str, Any]) -> str:
    """Where the product is kept: the user's/scanner's choice, else a guess."""
    stored = item.get("storage")
    if stored in ("fridge", "pantry", "freezer"):
        return stored
    return STORAGE_DEFAULT.get(item.get("category") or "", "pantry")


def estimate_days(
    category: str | None, name: str | None, storage: str | None = None
) -> int:
    """Typical shelf life in days from name keywords, else from the category."""
    text = (name or "").casefold()
    if storage == "freezer":
        for words, days in _FREEZER_KEYWORDS:
            if any(word in text for word in words):
                return days
        return FREEZER_DAYS.get(category or "other", FREEZER_DAYS["other"])
    for words, days in _KEYWORDS:
        if any(word in text for word in words):
            return days
    return DEFAULT_DAYS.get(category or "other", DEFAULT_DAYS["other"])


AI_BUFFER = 0.10


def shelf_source(item: dict[str, Any]) -> str:
    """Where the effective shelf life comes from: manual, ai or estimate."""
    manual = item.get("shelf_days")
    if isinstance(manual, int) and manual > 0:
        return "manual"
    ai = (item.get("ai_shelf") or {}).get(storage_of(item))
    if isinstance(ai, int) and ai > 0:
        return "ai"
    return "estimate"


def shelf_days(item: dict[str, Any]) -> int:
    """Effective shelf life: the user's value, else AI (minus 10 %), else the table."""
    source = shelf_source(item)
    if source == "manual":
        return item["shelf_days"]
    if source == "ai":
        return max(1, int(item["ai_shelf"][storage_of(item)] * (1 - AI_BUFFER)))
    return estimate_days(item.get("category"), item.get("name"), storage_of(item))


def typical_hold_days(item: dict[str, Any]) -> int | None:
    """Median days this product really lasted before it was used up."""
    holds = [h for h in item.get("hold_days", []) if isinstance(h, int | float)]
    return round(median(holds)) if len(holds) >= 2 else None


def days_left(item: dict[str, Any], now: datetime | None = None) -> int | None:
    """Estimated days until it should be used; None if not in stock/unknown."""
    stocked = item.get("stocked_at")
    if not stocked or not (item.get("stock") or 0) > 0:
        return None
    try:
        since = datetime.fromisoformat(stocked)
    except ValueError:
        return None
    age = ((now or datetime.now(UTC)) - since).days
    return shelf_days(item) - age


def warn_window(days: int) -> int:
    """How many days before the end the product counts as expiring soon."""
    return min(7, max(2, round(days * 0.2)))


def is_expiring(item: dict[str, Any], now: datetime | None = None) -> bool:
    """True when the estimated shelf life is nearly (or already) over."""
    left = days_left(item, now)
    return left is not None and left <= warn_window(shelf_days(item))
