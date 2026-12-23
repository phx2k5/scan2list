"""Quantity for the next scan (resets to 1 after one scan or a short time)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import Scan2ListConfigEntry
from .const import DOMAIN, MAX_QUANTITY
from .entity import Scan2ListEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: Scan2ListConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the quantity entity."""
    async_add_entities([NextQuantity(entry)])


class NextQuantity(Scan2ListEntity, NumberEntity):
    """How many units the next scan counts."""

    _attr_native_min_value = 1
    _attr_native_max_value = MAX_QUANTITY
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(self, entry: Scan2ListConfigEntry) -> None:
        """Init."""
        super().__init__(entry, "quantity")
        self._processor = entry.runtime_data

    async def async_added_to_hass(self) -> None:
        """Follow the processor (resets after the scan or a timeout)."""
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                f"{DOMAIN}_quantity_{self._entry.entry_id}",
                self.async_write_ha_state,
            )
        )

    @property
    def native_value(self) -> float:
        """Armed quantity."""
        return self._processor.next_quantity

    async def async_set_native_value(self, value: float) -> None:
        """Arm a quantity for the next scan."""
        self._processor.set_next_quantity(int(value))
