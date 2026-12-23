"""Async client for the Open Food/Beauty/Pet Food/Products Facts APIs."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import Any

import aiohttp

from .categories import classify_category
from .const import SOURCE_URLS, USER_AGENT

_LOGGER = logging.getLogger(__name__)

REQUEST_TIMEOUT = 10


class LookupUnavailable(Exception):
    """At least one source could not give a definitive lookup result."""


@dataclass(frozen=True)
class ProductInfo:
    """A product found in a database."""

    barcode: str
    name: str
    brand: str | None
    source: str
    category: str | None = None
    category_source: str | None = None


def extract_product(
    barcode: str, source: str, product: dict[str, Any], language: str
) -> ProductInfo | None:
    """Pick the best name for the user's language from an API product."""
    candidates = (
        f"product_name_{language}",
        "product_name",
        f"generic_name_{language}",
        "generic_name",
        "product_name_en",
        "product_name_de",
    )
    name = next(
        (str(product[key]).strip() for key in candidates if product.get(key)),
        "",
    )
    if not name:
        return None
    raw_brand = product.get("brands")
    brand = (
        raw_brand.split(",")[0].strip() or None if isinstance(raw_brand, str) else None
    )
    tags = product.get("categories_tags") or []
    groups = product.get("food_groups_tags") or []
    guess = classify_category(
        source,
        [
            *(tags if isinstance(tags, list) else []),
            *(groups if isinstance(groups, list) else []),
        ],
        name,
        str(
            product.get(f"generic_name_{language}") or product.get("generic_name") or ""
        ),
    )
    return ProductInfo(
        barcode=barcode,
        name=name,
        brand=brand,
        source=source,
        category=guess.category,
        category_source=guess.source,
    )


class OpenFactsClient:
    """Look a barcode up in the Open *Facts databases, in order."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        """Init with HA's shared aiohttp session."""
        self._session = session

    async def lookup(
        self, barcode: str, sources: list[str], language: str
    ) -> ProductInfo | None:
        """Return the first product found, or None."""
        failed = False
        for source in sources:
            if source not in SOURCE_URLS:
                continue
            try:
                product = await self._fetch(source, barcode, language)
            except (aiohttp.ClientError, TimeoutError, ValueError) as err:
                failed = True
                _LOGGER.warning("Lookup of %s in %s failed: %s", barcode, source, err)
                continue
            if product is None:
                continue
            if info := extract_product(barcode, source, product, language):
                return info
        if failed:
            raise LookupUnavailable(barcode)
        return None

    async def _fetch(
        self, source: str, barcode: str, language: str
    ) -> dict[str, Any] | None:
        fields = ",".join(
            (
                "product_name",
                f"product_name_{language}",
                "product_name_en",
                "product_name_de",
                "generic_name",
                f"generic_name_{language}",
                "brands",
                "categories_tags",
                "food_groups_tags",
            )
        )
        url = f"{SOURCE_URLS[source]}/api/v2/product/{barcode}.json"
        async with asyncio.timeout(REQUEST_TIMEOUT):
            resp = await self._session.get(
                url,
                params={"fields": fields},
                headers={"User-Agent": USER_AGENT},
            )
            if resp.status == 404:
                return None
            resp.raise_for_status()
            data = await resp.json(content_type=None)
        if not isinstance(data, dict) or data.get("status") not in (0, 1):
            raise ValueError("Invalid Open Facts response")
        if data["status"] == 0:
            return None
        if not isinstance(data.get("product"), dict):
            raise ValueError("Invalid Open Facts product")  # noqa: TRY004
        return data["product"]
