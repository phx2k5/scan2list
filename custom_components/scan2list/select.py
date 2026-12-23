"""Scan mode: consume (default) or restock the pantry."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import Scan2ListConfigEntry
from .const import DOMAIN, SCAN_MODES
from .entity import Scan2ListEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: Scan2ListConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the mode select when the pantry is on."""
    if entry.runtime_data.pantry_enabled:
        async_add_entities([ScanModeSelect(entry)])


class ScanModeSelect(Scan2ListEntity, SelectEntity):
    """What a scan does: use up a product, or put it into the pantry."""

    _attr_options = SCAN_MODES

    def __init__(self, entry: Scan2ListConfigEntry) -> None:
        """Init."""
        super().__init__(entry, "mode")
        self._processor = entry.runtime_data

    async def async_added_to_hass(self) -> None:
        """Subscribe to mode changes; never restore an armed session."""
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                f"{DOMAIN}_mode_{self._entry.entry_id}",
                self.async_write_ha_state,
            )
        )

    @property
    def extra_state_attributes(self) -> dict:
        expires = self._processor.mode_expires_at
        return {
            "expires_at": expires.isoformat() if expires else None,
            "require_mode": self._processor.require_mode,
            "timeout_minutes": self._processor.mode_timeout,
        }

    @property
    def current_option(self) -> str:
        """Current mode."""
        return self._processor.mode

    async def async_select_option(self, option: str) -> None:
        """Switch mode."""
        self._processor.set_mode(option)
