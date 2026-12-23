"""Small, local shopping-category classifier; no external runtime dependencies."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

CATEGORIES = (
    "dairy",
    "meat_fish",
    "fruit_veg",
    "bakery",
    "drinks",
    "snacks_sweets",
    "frozen",
    "pantry",
    "household",
    "drugstore",
    "pet",
    "other",
)
RULE_VERSION = 2


@dataclass(frozen=True)
class CategoryGuess:
    """A category and the evidence used to assign it."""

    category: str | None = None
    source: str | None = None


# Curated exact Open Facts category identifiers (not a copy of the taxonomy).
# Shopping departments take precedence over nutritional classification.
_SPECIFIC_TAGS = {
    "frozen": {"frozen-foods", "frozen-vegetables", "frozen-pizzas", "ice-creams"},
    "drinks": {
        "plant-based-milks",
        "plant-based-beverages",
        "fruit-juices",
        "fruit-nectars",
    },
    "snacks_sweets": {
        "potato-crisps",
        "potato-chips",
        "chocolates",
        "biscuits",
        "cookies",
    },
    "pantry": {
        "peanut-butters",
        "nut-butters",
        "canned-vegetables",
        "canned-fishes",
        "canned-fish",
        "dried-legumes",
        "canned-foods",
        "canned-legumes",
    },
}
_TAGS = {
    "dairy": {
        "dairies",
        "milks",
        "cheeses",
        "yogurts",
        "yoghurts",
        "butters",
        "eggs",
        "creams",
        "quarks",
        "milk-and-dairy-products",
    },
    "meat_fish": {
        "meats",
        "fish",
        "fishes",
        "seafood",
        "poultry",
        "sausages",
        "hams",
        "salami",
        "meat-products",
    },
    "fruit_veg": {
        "fruits",
        "vegetables",
        "fresh-fruits",
        "fresh-vegetables",
        "salads",
        "fruits-and-vegetables",
    },
    "bakery": {"breads", "bakery-products", "bread-rolls", "pastries", "toasts"},
    "drinks": {
        "beverages",
        "waters",
        "juices",
        "beers",
        "wines",
        "soft-drinks",
        "coffees",
        "teas",
        "alcoholic-beverages",
    },
    "snacks_sweets": {
        "snacks",
        "sweet-snacks",
        "salty-snacks",
        "confectioneries",
        "sugary-snacks",
    },
    "pantry": {
        "pastas",
        "rices",
        "cereals",
        "breakfast-cereals",
        "sauces",
        "condiments",
        "oils",
        "spices",
        "flours",
        "sugars",
        "soups",
        "jams",
        "noodles",
        "mueslis",
        "legumes",
    },
    "drugstore": {
        "toothpastes",
        "shampoos",
        "deodorants",
        "shower-gels",
        "cosmetics",
        "toothbrushes",
        "body-care",
    },
    "household": {
        "detergents",
        "laundry-detergents",
        "dishwashing-detergents",
        "cleaning-products",
        "toilet-papers",
        "garbage-bags",
    },
    "pet": {"pet-food", "dog-food", "cat-food", "cat-litter", "pet-supplies"},
}
# Whole words or phrases, including common German compound words.
_WORDS = {
    "frozen": (
        "tiefkühl",
        "tiefkühlkost",
        "tiefkühlpizza",
        "speiseeis",
        "eiscreme",
        "frozen",
        "ice cream",
    ),
    "dairy": (
        "milch",
        "vollmilch",
        "h milch",
        "käse",
        "joghurt",
        "quark",
        "butter",
        "sahne",
        "eier",
        "milk",
        "cheese",
        "yogurt",
        "yoghurt",
        "eggs",
    ),
    "meat_fish": (
        "fleisch",
        "wurst",
        "schinken",
        "hähnchen",
        "fisch",
        "lachs",
        "salami",
        "meat",
        "sausage",
        "ham",
        "chicken",
        "fish",
        "salmon",
    ),
    "fruit_veg": (
        "obst",
        "gemüse",
        "äpfel",
        "apfel",
        "banane",
        "tomaten",
        "kartoffeln",
        "fruit",
        "vegetables",
        "apple",
        "banana",
        "tomatoes",
        "potatoes",
    ),
    "bakery": (
        "brot",
        "brötchen",
        "toastbrot",
        "vollkornbrot",
        "bread",
        "rolls",
        "croissant",
    ),
    "drinks": (
        "wasser",
        "mineralwasser",
        "saft",
        "apfelsaft",
        "orangensaft",
        "kaffee",
        "tee",
        "bier",
        "wein",
        "limonade",
        "haferdrink",
        "sojadrink",
        "water",
        "juice",
        "coffee",
        "tea",
        "beer",
        "wine",
        "oat drink",
        "oat milk",
        "hafermilch",
    ),
    "snacks_sweets": (
        "schokolade",
        "vollmilchschokolade",
        "kekse",
        "chips",
        "gummibärchen",
        "chocolate",
        "cookies",
        "crisps",
        "candy",
        "biscuits",
    ),
    "pantry": (
        "nudeln",
        "pasta",
        "reis",
        "mehl",
        "zucker",
        "müsli",
        "konserve",
        "marmelade",
        "erdnussbutter",
        "tomatensauce",
        "olivenöl",
        "linsen",
        "rice",
        "flour",
        "sugar",
        "peanut butter",
        "canned",
        "sauce",
        "oil",
        "jam",
    ),
    "household": (
        "waschmittel",
        "vollwaschmittel",
        "spülmittel",
        "geschirrspülmittel",
        "allzweckreiniger",
        "glasreiniger",
        "toilettenpapier",
        "küchenrolle",
        "müllbeutel",
        "batterien",
        "laundry detergent",
        "dish soap",
        "dishwashing liquid",
        "toilet paper",
        "paper towels",
        "garbage bags",
    ),
    "drugstore": (
        "zahnpasta",
        "zahncreme",
        "zahnbürste",
        "shampoo",
        "duschgel",
        "deodorant",
        "deo",
        "seife",
        "handcreme",
        "rasiergel",
        "toothpaste",
        "toothbrush",
        "shower gel",
        "body lotion",
        "hand cream",
    ),
    "pet": (
        "hundefutter",
        "katzenfutter",
        "katzenstreu",
        "hundeleckerlis",
        "katzenleckerlis",
        "dog food",
        "cat food",
        "cat litter",
        "dog treats",
    ),
}
# Explicit product types which would otherwise match a second department.
_PHRASES = {
    "pantry": ("peanut butter", "erdnussbutter", "canned fish", "canned vegetables"),
    "drinks": ("oat milk", "oat drink", "haferdrink", "sojadrink", "hafermilch"),
    "snacks_sweets": ("milk chocolate", "vollmilchschokolade", "potato chips"),
    "household": ("dish soap", "laundry detergent"),
    "drugstore": ("hand cream", "handcreme"),
    "pet": ("dog food", "cat food", "cat litter"),
}


def _normalize(text: str) -> str:
    return " ".join(
        re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold())
    )


def _word_matches(text: str, rules: dict[str, tuple[str, ...]]) -> set[str]:
    padded = f" {_normalize(text)} "
    return {
        category
        for category, words in rules.items()
        if any(f" {_normalize(word)} " in padded for word in words)
    }


def classify_category(
    source: str | None,
    tags: list[str] | None = None,
    name: str = "",
    generic_name: str = "",
) -> CategoryGuess:
    """Use exact taxonomy tags, then product-type words, then narrow source hints."""
    canonical = {
        tag.casefold().removeprefix("en:")
        for tag in (tags or [])
        if isinstance(tag, str) and (":" not in tag or tag.casefold().startswith("en:"))
    }
    text = f"{generic_name} {name}"
    specific = {category for category, ids in _SPECIFIC_TAGS.items() if canonical & ids}
    matches = {category for category, ids in _TAGS.items() if canonical & ids}
    # Beauty and pet records can contain food-like ingredients or flavours
    # (body milk, chicken cat food). Prefer product types within their domain.
    if source in ("openbeautyfacts", "openpetfoodfacts"):
        nonfood = {"drugstore", "household", "pet"}
        matches &= nonfood
        specific &= nonfood
        phrases = _word_matches(text, _PHRASES) & nonfood
        words = _word_matches(text, _WORDS) & nonfood
        candidates = matches or phrases or words
        if len(candidates) == 1:
            provenance = "taxonomy" if matches else "keywords"
            return CategoryGuess(next(iter(candidates)), provenance)
        if candidates:
            return CategoryGuess()
        default = "drugstore" if source == "openbeautyfacts" else "pet"
        return CategoryGuess(default, "source")
    # Frozen is a shopping department, even when food also has other tags.
    if "frozen" in specific:
        return CategoryGuess("frozen", "taxonomy")
    if len(specific) == 1:
        return CategoryGuess(next(iter(specific)), "taxonomy")
    if len(specific) > 1:
        return CategoryGuess()
    phrases = _word_matches(text, _PHRASES)
    words = _word_matches(text, _WORDS)
    # Strong product-type phrases may resolve broad or conflicting tags.
    if len(phrases) == 1:
        return CategoryGuess(next(iter(phrases)), "keywords")
    if len(matches) == 1:
        return CategoryGuess(next(iter(matches)), "taxonomy")
    candidates = phrases or words
    if matches:
        candidates &= matches
    if len(candidates) == 1:
        return CategoryGuess(next(iter(candidates)), "keywords")
    if matches or candidates:
        return CategoryGuess()
    # Broad Products Facts is deliberately NOT a household default.
    return CategoryGuess()


def guess_category(source: str | None, tags: list[str] | None) -> str | None:
    """Compatibility wrapper for callers only interested in the category."""
    return classify_category(source, tags).category


def valid_rule(phrase: str, name: str, brand: str | None) -> bool:
    """A user-confirmed whole word or phrase, never a brand-only rule."""
    word = _normalize(phrase)
    return (
        3 <= len(word) <= 80
        and any(c.isalpha() for c in word)
        and word != _normalize(brand or "")
        and f" {word} " in f" {_normalize(name)} "
    )


def learned_category(name: str, products: list[dict]) -> CategoryGuess:
    """Apply confirmed rules only if every matching rule agrees."""
    padded = f" {_normalize(name)} "
    matches = {
        item["category"]
        for item in products
        if item.get("category_locked")
        and item.get("category") in CATEGORIES
        and (rule := item.get("category_rule"))
        and valid_rule(rule, item.get("name") or "", item.get("brand"))
        and f" {_normalize(rule)} " in padded
    }
    return (
        CategoryGuess(next(iter(matches)), "learned")
        if len(matches) == 1
        else CategoryGuess()
    )
