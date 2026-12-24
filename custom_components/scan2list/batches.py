"""Purchases ("batches") of one product.

For the user a product is one line with one stock number. Internally every
restock is a batch (quantity, when it came in, optional real best-before date),
so buying more while an old one is still there does not reset the old one.
"""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from datetime import UTC, date, datetime
from typing import Any


def _now() -> str:
    return datetime.now(UTC).isoformat()


def view(item: dict[str, Any]) -> list[dict[str, Any]]:
    """Batches of an item; older records without any become one virtual batch."""
    stored = item.get("batches")
    if isinstance(stored, list):
        return [b for b in stored if isinstance(b, dict) and (b.get("qty") or 0) > 0]
    stock = item.get("stock") or 0
    if stock > 0:
        return [{"qty": stock, "at": item.get("stocked_at") or _now(), "expires": None}]
    return []


def migrate(entry: dict[str, Any]) -> None:
    """Turn a plain stock number into one stored batch (once)."""
    if entry.get("stock") is None:
        return
    if not isinstance(entry.get("batches"), list):
        entry["batches"] = view(entry)
    sync(entry)


def sync(entry: dict[str, Any]) -> None:
    """Keep stock and the oldest arrival time in line with the batches."""
    batches = entry.get("batches")
    if not isinstance(batches, list):
        return
    entry["batches"] = [b for b in batches if (b.get("qty") or 0) > 0]
    if entry.get("stock") is not None:
        entry["stock"] = sum(b["qty"] for b in entry["batches"])
    ats = [b["at"] for b in entry["batches"] if b.get("at")]
    entry["stocked_at"] = min(ats) if ats else None


def snapshot(entry: dict[str, Any]) -> list[dict[str, Any]]:
    """Copy of the current batches, for an exact undo."""
    return deepcopy(view(entry))


def restore(entry: dict[str, Any], snap: list[dict[str, Any]]) -> None:
    """Put a snapshot back."""
    entry["batches"] = deepcopy(snap)
    if entry.get("stock") is None:
        entry["stock"] = 0
    sync(entry)


def add(entry: dict[str, Any], qty: int, storage: str | None = None) -> None:
    """Add a purchase; same-day purchases without own date are merged."""
    migrate(entry)
    if entry.get("stock") is None:
        entry["stock"] = 0
        entry["batches"] = []
    now = _now()
    batches = entry["batches"]
    last = batches[-1] if batches else None
    if (
        last
        and not last.get("expires")
        and str(last.get("at", ""))[:10] == now[:10]
        and last.get("storage") == storage
    ):
        last["qty"] += qty
    else:
        batches.append({"qty": qty, "at": now, "expires": None, "storage": storage})
    sync(entry)


def take(
    entry: dict[str, Any], qty: int, urgency: Callable[[dict[str, Any]], float]
) -> list[int]:
    """Use up qty, most urgent batch first. Returns days held of emptied batches."""
    migrate(entry)
    held: list[int] = []
    remaining = qty
    for batch in sorted(entry.get("batches", []), key=urgency):
        if remaining <= 0:
            break
        used = min(batch["qty"], remaining)
        batch["qty"] -= used
        remaining -= used
        if batch["qty"] == 0:
            try:
                held.append(
                    (datetime.now(UTC) - datetime.fromisoformat(batch["at"])).days
                )
            except (KeyError, ValueError, TypeError):
                pass
    sync(entry)
    return held


def expiry_date(batch: dict[str, Any]) -> date | None:
    """The real best-before date of a batch, if the user gave one."""
    raw = batch.get("expires")
    if not raw:
        return None
    try:
        return date.fromisoformat(raw)
    except (TypeError, ValueError):
        return None
