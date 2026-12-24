"""Local product database kept in HA storage."""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any
from uuid import uuid4

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from . import batches
from .categories import RULE_VERSION, classify_category, learned_category
from .const import SOURCE_MANUAL, STORAGE_KEY, STORAGE_VERSION

SAVE_DELAY = 10
PRODUCT_KEYS = (
    "opened",
    "name",
    "brand",
    "source",
    "manual",
    "count",
    "last_seen",
    "stock",
    "min_stock",
    "category",
    "category_source",
    "category_locked",
    "category_rule_version",
    "category_rule",
    "ai_category_attempted",
    "location",
    "alias_of",
    "shelf_days",
    "stocked_at",
    "list_item",
    "storage",
    "hold_days",
    "ai_shelf",
    "ai_shelf_tried",
    "batches",
)

HISTORY_LIMIT = 40


def _now() -> str:
    return datetime.now(UTC).isoformat()


class ProductDatabase:
    """Barcode -> product, with manual mappings that win over lookups."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Init the store."""
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._products: dict[str, dict[str, Any]] = {}
        self._history: list[dict[str, Any]] = []

    @property
    def history(self) -> list[dict[str, Any]]:
        """Recent bookings, newest first."""
        return self._history

    def log_history(self, journal: dict[str, Any]) -> str:
        """Remember one booking so it can be cancelled later."""
        hid = uuid4().hex[:8]
        qty = abs(journal.get("delta") or 0) or journal.get("quantity") or 1
        self._history.insert(
            0,
            {
                "id": hid,
                "ts": _now(),
                "barcode": journal["barcode"],
                "name": journal.get("name") or journal.get("item"),
                "kind": journal["kind"],
                "qty": qty,
                "delta": journal.get("delta") or 0,
                "list_added": journal.get("list_added"),
                "snap": journal.get("snap"),
                "after": journal.get("after"),
                "batch_at": journal.get("batch_at"),
                "completed": journal.get("completed"),
                "entry_id": journal.get("entry_id"),
                "undone": False,
            },
        )
        del self._history[HISTORY_LIMIT:]
        self._schedule_save()
        return hid

    def get_history(self, hid: str) -> dict[str, Any] | None:
        """One booking by id."""
        return next((h for h in self._history if h["id"] == hid), None)

    def annotate_history(self, hid: str | None, **values: Any) -> None:
        """Add details to a booking after the fact."""
        if hid and (rec := self.get_history(hid)):
            rec.update(values)
            self._schedule_save()

    def reduce_batch(self, barcode: str, at: str, qty: int) -> int:
        """Remove qty from the purchase made at `at`; returns what did not fit."""
        entry = self._products.get(self.resolve(barcode))
        if entry is None:
            return qty
        batches.migrate(entry)
        for batch in entry["batches"]:
            if batch["at"] == at:
                used = min(batch["qty"], qty)
                batch["qty"] -= used
                qty -= used
        entry["batches"] = [b for b in entry["batches"] if b["qty"] > 0]
        batches.sync(entry)
        self._schedule_save()
        return qty

    def mark_undone(self, hid: str | None) -> None:
        """Flag a booking as cancelled."""
        if hid and (rec := self.get_history(hid)):
            rec["undone"] = True
            self._schedule_save()

    def _payload(self) -> dict[str, Any]:
        return {"products": self._products, "history": self._history}

    async def async_load(self) -> None:
        """Load from disk."""
        data = await self._store.async_load()
        self._products = (data or {}).get("products", {})
        self._history = (data or {}).get("history", [])

    def _schedule_save(self) -> None:
        self._store.async_delay_save(self._payload, SAVE_DELAY)

    async def async_save_now(self) -> None:
        """Write to disk right away (on unload)."""
        await self._store.async_save(self._payload())

    def resolve(self, barcode: str) -> str:
        """Return the main barcode of a product (follows one alias hop)."""
        entry = self._products.get(barcode)
        if entry and (main := entry.get("alias_of")) and main in self._products:
            return main
        return barcode

    def get(self, barcode: str) -> dict[str, Any] | None:
        """Return the stored product (via its main barcode), or None."""
        return self._products.get(self.resolve(barcode))

    def barcodes_of(self, barcode: str) -> list[str]:
        """The main barcode first, then its aliases."""
        main = self.resolve(barcode)
        return [main] + sorted(
            code
            for code, item in self._products.items()
            if item.get("alias_of") == main
        )

    def add_alias(self, alias: str, main: str) -> None:
        """Make alias another barcode of the product main."""
        main = self.resolve(main)
        if main not in self._products:
            raise KeyError(main)
        if alias == main:
            return
        old = self._products.get(alias)
        if old and not old.get("alias_of"):
            # Fold an existing stand-alone product into the main one
            main_item = self._products[main]
            main_item["count"] = main_item.get("count", 0) + old.get("count", 0)
            if old.get("stock") is not None:
                main_item["stock"] = (main_item.get("stock") or 0) + old["stock"]
        # Keep a flat alias graph when merging a previously grouped product.
        for item in self._products.values():
            if item.get("alias_of") == alias:
                item["alias_of"] = main
        self._products[alias] = {"alias_of": main}
        self._schedule_save()

    def remove_alias(self, alias: str) -> bool:
        """Detach an alias barcode."""
        if (self._products.get(alias) or {}).get("alias_of") is None:
            return False
        del self._products[alias]
        self._schedule_save()
        return True

    def set_details(
        self, barcode: str, category: str | None = None, location: str | None = None
    ) -> None:
        """Set category and/or location of a product."""
        entry = self._products[self.resolve(barcode)]
        if category is not None:
            entry["category"] = category.strip() or None
            entry["category_source"] = "manual"
            entry["category_locked"] = True
            entry["category_rule_version"] = RULE_VERSION
        if location is not None:
            entry["location"] = location.strip() or None
        self._schedule_save()

    def set_category_rule(self, barcode: str, phrase: str) -> None:
        """Save or remove an explicitly confirmed learning rule."""
        entry = self._products[self.resolve(barcode)]
        entry["category_rule"] = phrase or None
        self._schedule_save()

    def mark_ai_attempt(self, barcode: str) -> dict[str, Any] | None:
        """Reserve a single optional AI attempt for a known uncategorized product."""
        entry = self.get(barcode)
        if (
            not entry
            or not entry.get("name")
            or any(
                entry.get(key)
                for key in ("category", "category_locked", "ai_category_attempted")
            )
        ):
            return None
        entry["ai_category_attempted"] = True
        self._schedule_save()
        return entry

    def apply_ai_category(
        self,
        barcode: str,
        original: dict[str, Any],
        name: str,
        brand: str | None,
        category: str,
    ) -> bool:
        """Ignore stale results, user corrections and any invalid category."""
        from .categories import CATEGORIES

        current = self.get(barcode)
        if (
            current is not original
            or current.get("name") != name
            or current.get("brand") != brand
            or current.get("category")
            or current.get("category_locked")
            or category not in CATEGORIES
        ):
            return False
        current.update(
            category=category,
            category_source="ai",
            category_locked=False,
            category_rule_version=RULE_VERSION,
        )
        self._schedule_save()
        return True

    @property
    def products(self) -> dict[str, dict[str, Any]]:
        """All stored products."""
        return self._products

    def remember(
        self,
        barcode: str,
        name: str | None,
        brand: str | None,
        source: str | None,
        category: str | None = None,
        category_source: str | None = None,
    ) -> dict[str, Any]:
        """Store a lookup result (or an unknown code, name None)."""
        barcode = self.resolve(barcode)
        entry = self._products.get(barcode)
        if entry is None or not entry.get("manual"):
            entry = {
                **(entry or {}),
                "name": name,
                "brand": brand,
                "source": source,
                "manual": False,
            }
            if not entry.get("category_locked") and not entry.get("category"):
                learned = learned_category(name or "", list(self._products.values()))
                entry["category"] = learned.category or category
                entry["category_source"] = learned.source or category_source
                entry["category_locked"] = False
                entry["category_rule_version"] = RULE_VERSION
        entry["count"] = entry.get("count", 0) + 1
        entry["last_seen"] = _now()
        self._products[barcode] = entry
        self._schedule_save()
        return entry

    def touch(self, barcode: str) -> dict[str, Any]:
        """Count one more scan of a known product."""
        entry = self._products[self.resolve(barcode)]
        self._classify_missing(entry)
        entry["count"] = entry.get("count", 0) + 1
        entry["last_seen"] = _now()
        self._schedule_save()
        return entry

    def _classify_missing(self, entry: dict[str, Any]) -> None:
        """Backfill missing categories locally, never overwrite existing decisions."""
        if (
            entry.get("category")
            or entry.get("category_locked")
            or not entry.get("name")
        ):
            return
        guess = learned_category(entry["name"], list(self._products.values()))
        if not guess.category:
            if entry.get("category_rule_version") == RULE_VERSION:
                return
            guess = classify_category(entry.get("source"), name=entry["name"])
        entry.update(
            category=guess.category,
            category_source=guess.source,
            category_locked=False,
            category_rule_version=RULE_VERSION,
        )

    def set_manual(self, barcode: str, name: str, brand: str | None) -> None:
        """Map a barcode to a name by hand."""
        barcode = self.resolve(barcode)
        entry = self._products.get(barcode, {})
        entry.update(
            {"name": name, "brand": brand, "source": SOURCE_MANUAL, "manual": True}
        )
        entry.setdefault("count", 0)
        if not entry.get("category") and not entry.get("category_locked"):
            entry.pop("category_rule_version", None)
            self._classify_missing(entry)
        self._products[barcode] = entry
        self._schedule_save()

    def set_stock(
        self, barcode: str, stock: int | None, min_stock: int | None = None
    ) -> dict[str, Any]:
        """Set the stock (None stops tracking) and optionally the minimum."""
        entry = self._products.setdefault(
            self.resolve(barcode),
            {"name": None, "brand": None, "source": None, "manual": False, "count": 0},
        )
        if stock is None:
            entry["stock"] = None
            entry.pop("batches", None)
            entry["stocked_at"] = None
        else:
            self._apply_stock(entry, max(0, int(stock)))
        if min_stock is not None:
            entry["min_stock"] = max(0, int(min_stock))
        self._schedule_save()
        return entry

    @staticmethod
    def _urgency(entry: dict[str, Any]):
        from .shelf_life import batch_days_left

        def key(batch: dict[str, Any]) -> float:
            left = batch_days_left(entry, batch)
            return 10**9 if left is None else left

        return key

    def _apply_stock(self, entry: dict[str, Any], new: int) -> None:
        """Bring the batches to the new total (more = new purchase, less = oldest first)."""
        from .shelf_life import storage_of

        batches.migrate(entry)
        old = entry.get("stock") or 0
        if entry.get("stock") is None:
            entry["stock"] = 0
            entry["batches"] = []
        if new > old:
            batches.add(entry, new - old, storage_of(entry))
        elif new < old:
            held = batches.take(entry, old - new, self._urgency(entry))
            if held:
                entry["hold_days"] = [*entry.get("hold_days", []), *held][-5:]
        if new <= 0:
            entry.pop("opened", None)
        batches.sync(entry)

    def set_opened(self, barcode: str, opened: bool) -> bool:
        """Mark the pack in use; it should be used up first."""
        entry = self._products.get(self.resolve(barcode))
        if entry is None or not (entry.get("stock") or 0) > 0:
            return False
        if opened:
            entry["opened"] = _now()
        else:
            entry.pop("opened", None)
        self._schedule_save()
        return True

    def thaw(self, barcode: str) -> bool:
        """Take a product out of the freezer; thawed food counts from now."""
        from .shelf_life import storage_of

        entry = self._products.get(self.resolve(barcode))
        if entry is None or storage_of(entry) != "freezer":
            return False
        entry.pop("storage", None)
        new = storage_of(entry)
        if new == "freezer":
            entry["storage"] = "fridge"
            new = "fridge"
        if (entry.get("stock") or 0) > 0:
            batches.migrate(entry)
            now = _now()
            for batch in entry["batches"]:
                if not batch.get("expires"):
                    batch["at"] = now
                batch["storage"] = new
            batches.sync(entry)
        self._schedule_save()
        return True

    def set_storage(
        self, barcode: str, storage: str | None, restart: bool = True
    ) -> None:
        """Set where a product is kept; moving stock restarts its shelf-life clock."""
        entry = self._products[self.resolve(barcode)]
        if storage not in ("fridge", "pantry", "freezer"):
            entry.pop("storage", None)
            self._schedule_save()
            return
        changed = entry.get("storage") != storage
        entry["storage"] = storage
        if changed and restart and (entry.get("stock") or 0) > 0:
            batches.migrate(entry)
            now = _now()
            for batch in entry["batches"]:
                if not batch.get("expires"):
                    batch["at"] = now
                batch["storage"] = storage
            batches.sync(entry)
        self._schedule_save()

    def set_expiry(self, barcode: str, expires: str | None) -> bool:
        """Set (or clear) the real best-before date of the latest purchase."""
        entry = self._products.get(self.resolve(barcode))
        if not entry or (entry.get("stock") or 0) <= 0:
            return False
        batches.migrate(entry)
        if expires:
            date.fromisoformat(expires)
        entry["batches"][-1]["expires"] = expires or None
        self._schedule_save()
        return True

    def snapshot_stock(self, barcode: str) -> list[dict[str, Any]]:
        """Copy of the batches for an exact undo."""
        entry = self._products.get(self.resolve(barcode))
        return batches.snapshot(entry) if entry else []

    def restore_stock(self, barcode: str, snap: list[dict[str, Any]]) -> int | None:
        """Put the batches back; returns the restored stock."""
        entry = self._products.get(self.resolve(barcode))
        if entry is None:
            return None
        batches.restore(entry, snap)
        self._schedule_save()
        return entry["stock"]

    @staticmethod
    def _validate_batches(code: str, record: dict[str, Any]) -> None:
        rows = record["batches"]
        if not isinstance(rows, list):
            raise ValueError(f"{code}: invalid batches")  # noqa: TRY004
        for row in rows:
            ok = (
                isinstance(row, dict)
                and type(row.get("qty")) is int
                and row["qty"] > 0
                and isinstance(row.get("at"), str)
                and row.get("storage") in (None, "fridge", "pantry", "freezer")
            )
            if ok:
                try:
                    datetime.fromisoformat(row["at"])
                    if row.get("expires"):
                        date.fromisoformat(row["expires"])
                except (TypeError, ValueError):
                    ok = False
            if not ok:
                raise ValueError(f"{code}: invalid batches")
        if record.get("stock") is not None:
            record["stock"] = sum(row["qty"] for row in rows)

    def mark_ai_shelf_attempt(
        self, barcode: str, storage: str
    ) -> dict[str, Any] | None:
        """Claim one AI shelf-life request per product and storage."""
        entry = self.get(barcode)
        if not entry or not entry.get("name") or entry.get("alias_of"):
            return None
        if storage in entry.get("ai_shelf", {}) or storage in entry.get(
            "ai_shelf_tried", []
        ):
            return None
        entry["ai_shelf_tried"] = [*entry.get("ai_shelf_tried", []), storage]
        self._schedule_save()
        return entry

    def apply_ai_shelf(
        self, barcode: str, original: dict[str, Any], storage: str, days: int
    ) -> bool:
        """Store an AI estimate unless the product changed meanwhile."""
        current = self.get(barcode)
        if (
            current is not original
            or storage not in ("fridge", "pantry", "freezer")
            or type(days) is not int
            or not 0 < days <= 3650
        ):
            return False
        current["ai_shelf"] = {**current.get("ai_shelf", {}), storage: days}
        self._schedule_save()
        return True

    def set_list_item(self, barcode: str, item: str | None) -> None:
        """Remember the placeholder text added to the list for an unknown code."""
        entry = self._products.get(self.resolve(barcode))
        if entry is None:
            return
        if item:
            entry["list_item"] = item
        else:
            entry.pop("list_item", None)
        self._schedule_save()

    def set_shelf_days(self, barcode: str, days: int | None) -> None:
        """Set or clear (None) the user's own shelf life for a product."""
        entry = self._products[self.resolve(barcode)]
        if days is None or days <= 0:
            entry.pop("shelf_days", None)
        else:
            entry["shelf_days"] = int(days)
        self._schedule_save()

    def change_stock(self, barcode: str, delta: int) -> int:
        """Add delta to the stock (starting from 0) and return the new stock."""
        entry = self._products[self.resolve(barcode)]
        self._apply_stock(entry, max(0, (entry.get("stock") or 0) + delta))
        self._schedule_save()
        return entry["stock"]

    def export(self) -> dict[str, Any]:
        """Everything, for a backup file."""
        return {"version": STORAGE_VERSION, "products": self._products}

    def import_products(
        self, products: dict[str, dict[str, Any]], replace: bool
    ) -> int:
        """Merge (or replace) products from a backup. Returns the count."""
        clean: dict[str, dict[str, Any]] = {}
        for barcode, item in products.items():
            if not isinstance(item, dict):
                continue
            code = "".join(str(barcode).split()).upper()
            if not code:
                continue
            record = {key: item[key] for key in item if key in PRODUCT_KEYS}
            for key in (
                "name",
                "brand",
                "category",
                "category_source",
                "location",
                "source",
                "last_seen",
                "alias_of",
                "category_rule",
            ):
                if record.get(key) is not None and not isinstance(record[key], str):
                    raise ValueError(f"{code}: invalid {key}")
            for key in ("stock", "min_stock", "count", "category_rule_version"):
                value = record.get(key)
                if key == "count" and value is None:
                    record.pop(key, None)
                if value is not None and (type(value) is not int or value < 0):
                    raise ValueError(f"{code}: invalid {key}")
            shelf = record.get("ai_shelf")
            if shelf is not None and not (
                isinstance(shelf, dict)
                and all(
                    k in ("fridge", "pantry", "freezer")
                    and type(v) is int
                    and 0 < v <= 3650
                    for k, v in shelf.items()
                )
            ):
                raise ValueError(f"{code}: invalid ai_shelf")
            if "ai_shelf_tried" in record and not (
                isinstance(record["ai_shelf_tried"], list)
                and all(
                    k in ("fridge", "pantry", "freezer")
                    for k in record["ai_shelf_tried"]
                )
            ):
                raise ValueError(f"{code}: invalid ai_shelf_tried")
            if "batches" in record:
                self._validate_batches(code, record)
            for key in ("manual", "category_locked", "ai_category_attempted"):
                if key in record and type(record[key]) is not bool:
                    raise ValueError(f"{code}: invalid {key}")
            if record.get("alias_of"):
                record = {"alias_of": "".join(record["alias_of"].split()).upper()}
            clean[code] = record
        merged = (
            {}
            if replace
            else {code: dict(item) for code, item in self._products.items()}
        )
        for code, item in clean.items():
            if item.get("alias_of"):
                merged[code] = item
            else:
                current = merged.get(code, {})
                merged[code] = {**({} if current.get("alias_of") else current), **item}
        for code, item in merged.items():
            target = item.get("alias_of")
            if target and (
                code == target or target not in merged or merged[target].get("alias_of")
            ):
                raise ValueError(f"{code}: invalid alias target")
        self._products = merged
        self._schedule_save()
        return len(clean)

    def delete(self, barcode: str) -> bool:
        """Forget a product with all its barcodes."""
        barcode = self.resolve(barcode)
        if self._products.pop(barcode, None) is None:
            return False
        for code in [
            c for c, i in self._products.items() if i.get("alias_of") == barcode
        ]:
            del self._products[code]
        self._schedule_save()
        return True
