"""Rough shelf-life estimates per category, own table (no external data).

Values are typical days a sealed product keeps once bought and stored as usual.
They are estimates, not the printed best-before date. A per-product value the
user sets always wins.
"""

from __future__ import annotations

import re
from datetime import UTC, datetime
from statistics import median
from typing import Any

from . import batches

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

# Rules for room/fridge storage, first match wins:
# (words, days, only_categories, skipped_categories)
# A word matches a whole word or the END of a German compound ("Schlagsahne",
# "Fruchtjoghurt"); a trailing "*" also matches the start ("Hack*" -> Hackfleisch).
# Words with a space or hyphen match anywhere in the name.
_FRIDGE = {"dairy", "meat_fish", "fruit_veg", "bakery", "frozen"}
_Rule = tuple[
    tuple[str, ...], int, "frozenset[str | None] | None", "frozenset[str | None] | None"
]


def _rule(words: tuple[str, ...], days: int, only=None, skip=None) -> _Rule:
    return (
        words,
        days,
        None if only is None else frozenset(only),
        None if skip is None else frozenset(skip),
    )


_KEYWORDS: tuple[_Rule, ...] = (
    _rule(("h-milch", "haltbare milch", "uht"), 120),
    _rule(
        (
            "thunfisch",
            "sardine",
            "sardinen",
            "makrele",
            "hering",
            "konserve",
            "ravioli",
        ),
        540,
    ),
    _rule(("knäckebrot", "zwieback", "cracker", "reiswaffel", "reiswaffeln"), 180),
    _rule(("hartkäse*", "parmesan", "grana*", "bergkäse", "gouda am stück"), 60),
    _rule(("joghurt", "yoghurt", "quark", "skyr"), 18),
    _rule(("sahne", "schmand", "creme fraiche", "crème fraîche"), 14),
    _rule(("frischkäse",), 21),
    _rule(("buttermilch",), 14),
    _rule(("butter",), 60, only={None, "dairy"}),
    _rule(("eier",), 28),
    _rule(("hack*", "gehackt*", "geschnetzelt*", "mett"), 2),
    _rule(("salami", "hartwurst", "landjäger", "kabanos"), 45),
    _rule(("schinken", "aufschnitt", "wurst", "leberkäse"), 7),
    _rule(("lachs", "fisch", "forelle", "garnelen"), 3),
    _rule(("salat", "spinat", "pilze", "champignons", "beeren", "erdbeer*"), 4),
    _rule(
        ("banane", "bananen", "tomate", "tomaten", "gurke", "paprika", "zucchini"), 6
    ),
    _rule(
        (
            "kartoffel",
            "kartoffeln",
            "zwiebel",
            "zwiebeln",
            "knoblauch",
            "karotte",
            "karotten",
            "möhre",
            "möhren",
            "apfel",
            "äpfel",
        ),
        30,
    ),
    _rule(("brot", "brötchen", "toast", "kuchen"), 5, only={None, "bakery"}),
    _rule(("milchreis", "grießbrei", "pudding"), 21, only={"dairy"}),
    _rule(
        ("nudeln", "reis", "mehl", "zucker", "linsen", "passierte", "dose"),
        540,
        skip=_FRIDGE,
    ),
)


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-zäöüß0-9]+", text)


def _word_matches(word: str, text: str, tokens: list[str]) -> bool:
    if " " in word or "-" in word:
        return word in text
    if word.endswith("*"):
        stem = word[:-1]
        return any(token.startswith(stem) for token in tokens)
    return any(token == word or token.endswith(word) for token in tokens)


def _keyword_days(category: str | None, name: str) -> int | None:
    text = name.casefold()
    tokens = _tokens(text)
    for words, days, only, skip in _KEYWORDS:
        if only is not None and category not in only:
            continue
        if skip is not None and category in skip:
            continue
        if any(_word_matches(word, text, tokens) for word in words):
            return days
    return None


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
    if (days := _keyword_days(category, name or "")) is not None:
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


def batch_days_left(
    item: dict[str, Any], batch: dict[str, Any], now: datetime | None = None
) -> int | None:
    """Days left for one purchase: its real date if given, else the estimate."""
    current = now or datetime.now(UTC)
    if (expires := batches.expiry_date(batch)) is not None:
        return (expires - current.date()).days
    try:
        since = datetime.fromisoformat(batch["at"])
    except (KeyError, ValueError, TypeError):
        return None
    return shelf_days(item) - (current - since).days


def warn_window(days: int) -> int:
    """How many days before the end the product counts as expiring soon."""
    return min(7, max(2, round(days * 0.2)))


def batch_info(
    item: dict[str, Any], now: datetime | None = None
) -> list[dict[str, Any]]:
    """Per purchase: quantity, days left, real date and whether it is urgent."""
    rows = []
    for batch in batches.view(item):
        left = batch_days_left(item, batch, now)
        if left is None:
            continue
        explicit = batches.expiry_date(batch) is not None
        window = 3 if explicit else warn_window(shelf_days(item))
        rows.append(
            {
                "qty": batch["qty"],
                "days_left": left,
                "expires": batch.get("expires") if explicit else None,
                "explicit": explicit,
                "expiring": left <= window,
            }
        )
    return sorted(rows, key=lambda row: row["days_left"])


def days_left(item: dict[str, Any], now: datetime | None = None) -> int | None:
    """Days until the most urgent purchase should be used; None if not in stock."""
    if not (item.get("stock") or 0) > 0:
        return None
    rows = batch_info(item, now)
    return rows[0]["days_left"] if rows else None


def is_expiring(item: dict[str, Any], now: datetime | None = None) -> bool:
    """True when any purchase is nearly (or already) out of date."""
    if not (item.get("stock") or 0) > 0:
        return False
    return any(row["expiring"] for row in batch_info(item, now))


def expiring_qty(item: dict[str, Any], now: datetime | None = None) -> int:
    """How many pieces are in the urgent purchases."""
    if not (item.get("stock") or 0) > 0:
        return 0
    return sum(row["qty"] for row in batch_info(item, now) if row["expiring"])
