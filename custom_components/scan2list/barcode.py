"""Barcode helpers."""

from __future__ import annotations

import re

_DIGITS = re.compile(r"^\d+$")


def normalize(code: str) -> str:
    """Strip whitespace and upper-case a scanned code."""
    return "".join(code.split()).upper()


def is_gtin(code: str) -> bool:
    """Return True for a GTIN-8/12/13/14 (EAN/UPC) with a valid check digit."""
    if not _DIGITS.match(code) or len(code) not in (8, 12, 13, 14):
        return False
    digits = [int(c) for c in code]
    check = digits.pop()
    total = sum(d * (3 if i % 2 == 0 else 1) for i, d in enumerate(reversed(digits)))
    return (10 - total % 10) % 10 == check
