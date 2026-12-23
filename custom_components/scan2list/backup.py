"""Read and write product backups (JSON or CSV)."""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

CSV_FIELDS = (
    "barcode",
    "name",
    "brand",
    "stock",
    "min_stock",
    "count",
    "source",
    "category",
    "category_source",
    "category_locked",
    "category_rule_version",
    "category_rule",
    "ai_category_attempted",
    "location",
    "alias_of",
)


def _int_or_none(value: Any) -> int | None:
    if value in (None, ""):
        return None
    return int(float(value))


def dump(products: dict[str, dict[str, Any]], path: Path, version: int) -> None:
    """Write products to path; CSV if it ends with .csv, else JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".csv":
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=CSV_FIELDS, delimiter=";")
        writer.writeheader()
        for barcode, item in sorted(products.items()):
            writer.writerow(
                {"barcode": barcode, **{k: item.get(k) for k in CSV_FIELDS[1:]}}
            )
        path.write_text(buf.getvalue(), encoding="utf-8-sig")
        return
    path.write_text(
        json.dumps(
            {"version": version, "products": products}, indent=2, ensure_ascii=False
        ),
        encoding="utf-8",
    )


def load(path: Path) -> dict[str, dict[str, Any]]:
    """Read products from a JSON or CSV backup."""
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".csv":
        sample = text[:2048]
        delimiter = ";" if sample.count(";") >= sample.count(",") else ","
        products: dict[str, dict[str, Any]] = {}
        for row in csv.DictReader(io.StringIO(text), delimiter=delimiter):
            barcode = (row.get("barcode") or "").strip()
            name = (row.get("name") or "").strip()
            if not barcode:
                continue
            item: dict[str, Any] = {
                "name": name or None,
                "brand": (row.get("brand") or "").strip() or None,
                "source": (row.get("source") or "").strip()
                or ("manual" if name else None),
                "manual": bool(name) and (row.get("source") or "manual") == "manual",
            }
            for key in ("category", "category_source", "location", "alias_of"):
                if value := (row.get(key) or "").strip():
                    item[key] = value
            if "category_rule" in row:
                item["category_rule"] = (row["category_rule"] or "").strip() or None
            attempted = (row.get("ai_category_attempted") or "").strip().lower()
            if attempted in ("true", "false"):
                item["ai_category_attempted"] = attempted == "true"
            locked = (row.get("category_locked") or "").strip().lower()
            if locked in ("true", "false"):
                item["category_locked"] = locked == "true"
                if locked == "true" and not item.get("category"):
                    item["category"] = None
            for key in ("stock", "min_stock", "count", "category_rule_version"):
                if (value := _int_or_none(row.get(key))) is not None:
                    item[key] = value
            products[barcode] = item
        return products
    data = json.loads(text)
    products = data.get("products", data) if isinstance(data, dict) else {}
    if not isinstance(products, dict):
        raise ValueError("No products in file")  # noqa: TRY004
    return products


BACKUP_DIR = "scan2list_backups"
BACKUP_PREFIX = "scan2list_"


def auto_backup(
    products: dict[str, dict[str, Any]],
    folder: Path,
    version: int,
    now: datetime,
    *,
    min_age_days: int = 7,
    keep: int = 8,
    force: bool = False,
    tag: str = "",
) -> Path | None:
    """Write a dated JSON backup unless a recent one exists; keep the newest few."""
    if not products:
        return None
    existing = sorted(folder.glob(f"{BACKUP_PREFIX}*.json")) if folder.is_dir() else []
    if not force and existing:
        newest = datetime.fromtimestamp(existing[-1].stat().st_mtime, tz=now.tzinfo)
        if now - newest < timedelta(days=min_age_days):
            return None
    name = f"{BACKUP_PREFIX}{now:%Y-%m-%d_%H%M%S}{tag}.json"
    path = folder / name
    dump(products, path, version)
    backups = sorted(folder.glob(f"{BACKUP_PREFIX}*.json"))
    for old in backups[:-keep]:
        old.unlink(missing_ok=True)
    return path
