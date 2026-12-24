"""Short, speakable pantry reports (for an Alexa announcement or a script)."""

from __future__ import annotations

from typing import Any

from .shelf_life import days_left, expiring_qty, is_expiring, storage_of

CATEGORY_NAMES: dict[str, dict[str, str]] = {
    "de": {
        "dairy": "Milchprodukte",
        "meat_fish": "Fleisch und Fisch",
        "fruit_veg": "Obst und Gemüse",
        "bakery": "Backwaren",
        "drinks": "Getränke",
        "snacks_sweets": "Snacks und Süßes",
        "frozen": "Tiefkühlware",
        "pantry": "Vorrat",
        "household": "Haushalt",
        "drugstore": "Drogerie",
        "pet": "Tierbedarf",
        "other": "Sonstiges",
    },
    "en": {
        "dairy": "dairy",
        "meat_fish": "meat and fish",
        "fruit_veg": "fruit and vegetables",
        "bakery": "bakery",
        "drinks": "drinks",
        "snacks_sweets": "snacks and sweets",
        "frozen": "frozen food",
        "pantry": "pantry",
        "household": "household",
        "drugstore": "drugstore",
        "pet": "pet supplies",
        "other": "other",
    },
}

TEXT: dict[str, dict[str, str]] = {
    "de": {
        "empty": "Im Vorrat ist nichts erfasst.",
        "total": "Im Vorrat sind {n} Produkte.",
        "by_cat": "Davon {parts}.",
        "low": "Bald leer: {items}.",
        "expiring": "Bald ablaufen: {items}.",
        "none_low": "Nichts ist knapp.",
        "none_expiring": "Nichts läuft bald ab.",
        "more": "und {n} weitere",
        "product": "{name}: {n} Stück.",
        "product_sum": "{name}: insgesamt {n} Stück. {detail}.",
        "no_product": "{name} habe ich nicht im Vorrat.",
        "days": "{name} in {d} Tagen",
        "overdue": "{name} überfällig",
        "part_days": "{n} von {total} {name} in {d} Tagen",
        "part_overdue": "{n} von {total} {name} überfällig",
        "in_storage": "{label}: {items}.",
        "storage_none": "{label} ist leer.",
        "storage": {
            "fridge": "Im Kühlschrank",
            "pantry": "Im Vorrat",
            "freezer": "Im Gefrierer",
        },
    },
    "en": {
        "empty": "Nothing is tracked in the pantry.",
        "total": "There are {n} products in the pantry.",
        "by_cat": "That is {parts}.",
        "low": "Running low: {items}.",
        "expiring": "Expiring soon: {items}.",
        "none_low": "Nothing is running low.",
        "none_expiring": "Nothing expires soon.",
        "more": "and {n} more",
        "product": "{name}: {n}.",
        "product_sum": "{name}: {n} in total. {detail}.",
        "no_product": "{name} is not in the pantry.",
        "days": "{name} in {d} days",
        "overdue": "{name} overdue",
        "part_days": "{n} of {total} {name} in {d} days",
        "part_overdue": "{n} of {total} {name} overdue",
        "in_storage": "{label}: {items}.",
        "storage_none": "{label} is empty.",
        "storage": {
            "fridge": "In the fridge",
            "pantry": "In the pantry",
            "freezer": "In the freezer",
        },
    },
}

MODES = ("summary", "low", "expiring", "fridge", "pantry", "freezer", "product")


def _join(names: list[str], limit: int, more: str) -> str:
    shown = names[:limit]
    text = ", ".join(shown)
    if len(names) > limit:
        text += ", " + more.format(n=len(names) - limit)
    return text


def build_report(
    products: dict[str, dict[str, Any]],
    mode: str,
    language: str,
    default_min: int,
    limit: int = 6,
    product: str | None = None,
) -> tuple[str, int]:
    """Return (speakable text, number of products it is about)."""
    lang = "de" if language.startswith("de") else "en"
    t = TEXT[lang]
    tracked = [
        (barcode, item)
        for barcode, item in products.items()
        if not item.get("alias_of")
        and item.get("name")
        and item.get("stock") is not None
        and item["stock"] > 0
    ]
    name = lambda item: item["name"]

    if mode == "product":
        wanted = (product or "").casefold().strip()
        hits = [i for _, i in tracked if wanted and wanted in name(i).casefold()]
        if not hits:
            return t["no_product"].format(name=product or "?"), 0
        if len(hits) == 1:
            return t["product"].format(name=name(hits[0]), n=hits[0]["stock"]), 1
        total = sum(i["stock"] for i in hits)
        detail = ", ".join(f"{name(i)} {i['stock']}" for i in hits[:limit])
        return t["product_sum"].format(name=product, n=total, detail=detail), len(hits)

    low = sorted(
        (
            i
            for _, i in tracked
            if i["stock"]
            < (default_min if i.get("min_stock") is None else i["min_stock"])
        ),
        key=name,
    )
    # products used up completely are "low" too
    empty = sorted(
        (
            i
            for i in products.values()
            if not i.get("alias_of")
            and i.get("name")
            and i.get("stock") == 0
            and (default_min if i.get("min_stock") is None else i["min_stock"]) > 0
        ),
        key=name,
    )
    low_names = [name(i) for i in [*low, *empty]]
    soon = sorted(
        (i for _, i in tracked if is_expiring(i)), key=lambda i: days_left(i) or 0
    )

    def soon_text(item: dict[str, Any]) -> str:
        left = days_left(item) or 0
        n, total = expiring_qty(item), item.get("stock") or 0
        if 0 < n < total:
            key = "part_overdue" if left < 0 else "part_days"
            return t[key].format(n=n, total=total, name=name(item), d=left)
        if left < 0:
            return t["overdue"].format(name=name(item))
        return t["days"].format(name=name(item), d=left)

    if mode == "low":
        if not low_names:
            return t["none_low"], 0
        return t["low"].format(items=_join(low_names, limit, t["more"])), len(low_names)
    if mode == "expiring":
        if not soon:
            return t["none_expiring"], 0
        return t["expiring"].format(
            items=_join([soon_text(i) for i in soon], limit, t["more"])
        ), len(soon)
    if mode in ("fridge", "pantry", "freezer"):
        label = t["storage"][mode]
        names = sorted(name(i) for _, i in tracked if storage_of(i) == mode)
        if not names:
            return t["storage_none"].format(label=label), 0
        return t["in_storage"].format(
            label=label, items=_join(names, limit, t["more"])
        ), len(names)

    # summary
    if not tracked:
        return t["empty"], 0
    parts_by_cat: dict[str, int] = {}
    for _, item in tracked:
        cat = item.get("category") or "other"
        parts_by_cat[cat] = parts_by_cat.get(cat, 0) + 1
    ordered = sorted(parts_by_cat.items(), key=lambda kv: -kv[1])
    cats = CATEGORY_NAMES[lang]
    parts = ", ".join(f"{n} {cats.get(c, c)}" for c, n in ordered[:4])
    sentences = [t["total"].format(n=len(tracked)), t["by_cat"].format(parts=parts)]
    if low_names:
        sentences.append(t["low"].format(items=_join(low_names, limit, t["more"])))
    if soon:
        sentences.append(
            t["expiring"].format(
                items=_join([soon_text(i) for i in soon], limit, t["more"])
            )
        )
    return " ".join(sentences), len(tracked)


def scan_phrase(result: Any, language: str) -> str | None:
    """One short sentence to speak after a scan, or None to stay silent."""
    de = language.startswith("de")
    name = result.product_name or result.item
    code = result.result
    stock = result.stock
    if code == "restocked" and name:
        return f"{name}, jetzt {stock}" if de else f"{name}, now {stock}"
    if code == "in_stock" and name:
        return f"{name}, noch {stock}" if de else f"{name}, {stock} left"
    if code == "added" and name:
        if not result.known:
            return (
                "Unbekanntes Produkt auf der Liste" if de else "Unknown product added"
            )
        if stock is not None:
            return (
                f"{name}, noch {stock}, auf der Liste"
                if de
                else f"{name}, {stock} left, added to the list"
            )
        return f"{name} auf der Liste" if de else f"{name} added to the list"
    if code == "already_on_list" and name:
        return (
            f"{name} steht schon auf der Liste"
            if de
            else f"{name} is already on the list"
        )
    if code == "undone":
        return (
            f"Rückgängig: {name}" if de and name else ("Rückgängig" if de else "Undone")
        )
    if code == "nothing_to_undo":
        return "Nichts rückgängig zu machen" if de else "Nothing to undo"
    if code == "info" and result.item:
        return result.item
    if code == "quantity_set":
        return f"Menge {result.quantity}" if de else f"Quantity {result.quantity}"
    if code == "mode_changed":
        names = {
            "consume": ("Verbrauchen", "Use up"),
            "restock": ("Einlagern", "Restock"),
            "locked": ("Gesperrt", "Locked"),
        }
        label = names.get(result.mode)
        return label[0 if de else 1] if label else None
    if code == "mode_locked":
        return "Scanner gesperrt" if de else "Scanner locked"
    if code == "error":
        return "Fehler beim Scannen" if de else "Scan error"
    if code == "not_a_product":
        return "Kein Produktbarcode" if de else "Not a product barcode"
    return None
