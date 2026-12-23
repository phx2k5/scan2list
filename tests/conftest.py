"""Fixtures."""

from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

pytest_plugins = "pytest_homeassistant_custom_component"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load custom_components in every test."""
    yield


@pytest.fixture
async def shopping_list(hass: HomeAssistant) -> None:
    """A real, empty to-do list to write to (kept in memory)."""
    patcher = patch(
        "homeassistant.components.shopping_list.ShoppingData.save", lambda self: None
    )
    patcher.start()
    loader = patch(
        "homeassistant.components.shopping_list.load_json_array", return_value=[]
    )
    loader.start()
    entry = MockConfigEntry(domain="shopping_list")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    yield
    patcher.stop()
    loader.stop()
