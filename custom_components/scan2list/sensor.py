"""Sensors: last scan per scanner, and the pantry."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_interval

from . import Scan2ListConfigEntry
from .const import (
    CONF_DEFAULT_MIN_STOCK,
    DEFAULT_MIN_STOCK,
    DOMAIN,
    SIGNAL_DB_UPDATED,
)
from .entity import Scan2ListEntity
from .processor import ScanResult, signal_scan
from .shelf_life import days_left, expiring_qty, is_expiring

MAX_LISTED = 100


async def async_setup_entry(
    hass: HomeAssistant,
    entry: Scan2ListConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors."""
    entities: list[SensorEntity] = [LastScanSensor(entry)]
    if entry.runtime_data.pantry_enabled:
        entities.append(PantrySensor(entry))
        entities.append(ExpiringSensor(entry))
    async_add_entities(entities)


class LastScanSensor(Scan2ListEntity, SensorEntity):
    """The product scanned last, with details as attributes."""

    def __init__(self, entry: Scan2ListConfigEntry) -> None:
        """Init."""
        super().__init__(entry, "last_scan")
        self._result: ScanResult | None = entry.runtime_data.last_result

    async def async_added_to_hass(self) -> None:
        """Listen for scans."""
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, signal_scan(self._entry.entry_id), self._on_scan
            )
        )

    @callback
    def _on_scan(self, result: ScanResult) -> None:
        self._result = result
        self.async_write_ha_state()

    @property
    def native_value(self) -> str | None:
        """Item text, or the barcode if nothing was added."""
        if self._result is None:
            return None
        return (self._result.item or self._result.barcode)[:255]

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Scan details."""
        if self._result is None:
            return None
        return self._result.as_dict()


class PantrySensor(Scan2ListEntity, SensorEntity):
    """Number of products in stock; products and low stock as attributes."""

    def __init__(self, entry: Scan2ListConfigEntry) -> None:
        """Init."""
        super().__init__(entry, "pantry")

    async def async_added_to_hass(self) -> None:
        """Update on scans and database changes."""
        for signal in (signal_scan(self._entry.entry_id), SIGNAL_DB_UPDATED):
            self.async_on_remove(
                async_dispatcher_connect(self.hass, signal, self._refresh)
            )
        # shelf life runs out with time, not only on scans
        self.async_on_remove(
            async_track_time_interval(self.hass, self._refresh, timedelta(hours=1))
        )

    @callback
    def _refresh(self, *_: Any) -> None:
        self.async_write_ha_state()

    def _tracked(self) -> list[dict[str, Any]]:
        default_min = int(
            self._entry.options.get(
                CONF_DEFAULT_MIN_STOCK,
                self._entry.data.get(CONF_DEFAULT_MIN_STOCK, DEFAULT_MIN_STOCK),
            )
        )
        rows = []
        for barcode, item in self.hass.data[DOMAIN].db.products.items():
            if item.get("stock") is None:
                continue
            min_stock = item.get("min_stock")
            rows.append(
                {
                    "barcode": barcode,
                    "name": item.get("name") or barcode,
                    "stock": item["stock"],
                    "min_stock": default_min if min_stock is None else min_stock,
                }
            )
        return sorted(rows, key=lambda row: str(row["name"]).casefold())

    @property
    def native_value(self) -> int:
        """Products with stock > 0."""
        return sum(1 for row in self._tracked() if row["stock"] > 0)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Stock list and products below their minimum."""
        rows = self._tracked()
        return {
            "products": rows[:MAX_LISTED],
            "low_stock": [r["name"] for r in rows if r["stock"] < r["min_stock"]][
                :MAX_LISTED
            ],
        }


class ExpiringSensor(PantrySensor):
    """Products whose estimated shelf life is nearly over."""

    def __init__(self, entry: Scan2ListConfigEntry) -> None:
        """Init."""
        Scan2ListEntity.__init__(self, entry, "expiring")

    def _expiring(self) -> list[dict[str, Any]]:
        rows = []
        for barcode, item in self.hass.data[DOMAIN].db.products.items():
            if is_expiring(item):
                rows.append(
                    {
                        "barcode": barcode,
                        "name": item.get("name") or barcode,
                        "days_left": days_left(item),
                        "quantity": expiring_qty(item),
                    }
                )
        return sorted(rows, key=lambda row: row["days_left"])

    @property
    def native_value(self) -> int:
        """Number of products to use up soon."""
        return len(self._expiring())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The products, most urgent first (estimate, not the printed date)."""
        return {"products": self._expiring()[:MAX_LISTED], "estimate": True}
