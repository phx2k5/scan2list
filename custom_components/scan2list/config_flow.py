"""Config flow for Scan2List."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import selector

from .const import (
    ALL_SOURCES,
    CONF_ANNOUNCE_ENTITY,
    CONF_COMPLETE_ON_RESTOCK,
    CONF_DEFAULT_MIN_STOCK,
    CONF_DEVICE_FILTER,
    CONF_DUPLICATE_WINDOW,
    CONF_FEEDBACK,
    CONF_INCLUDE_BRAND,
    CONF_INPUT,
    CONF_MEDIA_PLAYER,
    CONF_MODE_TIMEOUT,
    CONF_NOTIFY_TARGETS,
    CONF_PANTRY,
    CONF_PANTRY_ENABLED,
    CONF_PERSISTENT_NOTIFICATION,
    CONF_REQUIRE_MODE,
    CONF_SKIP_IF_ON_LIST,
    CONF_SOUND_ERROR,
    CONF_SOUND_OK,
    CONF_SOUND_UNKNOWN,
    CONF_SOURCES,
    CONF_STORAGE,
    CONF_TODO_ENTITY,
    CONF_UNKNOWN_MODE,
    DEFAULT_COMPLETE_ON_RESTOCK,
    DEFAULT_DUPLICATE_WINDOW,
    DEFAULT_INCLUDE_BRAND,
    DEFAULT_MIN_STOCK,
    DEFAULT_MODE_TIMEOUT,
    DEFAULT_PERSISTENT_NOTIFICATION,
    DEFAULT_SKIP_IF_ON_LIST,
    DEFAULT_UNKNOWN_MODE,
    DOMAIN,
    INPUT_KEYBOARD_REMOTE,
    INPUT_TYPES,
    SECTIONS,
    STORAGES,
    UNKNOWN_MODES,
)

KEYBOARD_REMOTE_DOMAIN = "keyboard_remote"


def _known_devices(hass: HomeAssistant) -> list[str]:
    """Device names/paths from Keyboard Remote, as suggestions."""
    found: set[str] = set()
    for entry in hass.config_entries.async_entries(KEYBOARD_REMOTE_DOMAIN):
        for key in ("device_name", "device_path", "device_descriptor"):
            if value := entry.data.get(key):
                found.add(str(value))
    return sorted(found)


def _notify_services(hass: HomeAssistant) -> list[str]:
    skip = {"persistent_notification", "send_message"}
    return sorted(
        f"notify.{name}"
        for name in hass.services.async_services_for_domain("notify")
        if name not in skip
    )


def _suggested(values: dict[str, Any], key: str) -> dict[str, Any]:
    return {"suggested_value": values.get(key)}


def _feedback_schema(hass: HomeAssistant, values: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Optional(
                CONF_NOTIFY_TARGETS, description=_suggested(values, CONF_NOTIFY_TARGETS)
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=_notify_services(hass), multiple=True, custom_value=True
                )
            ),
            vol.Optional(
                CONF_PERSISTENT_NOTIFICATION,
                description={
                    "suggested_value": values.get(
                        CONF_PERSISTENT_NOTIFICATION, DEFAULT_PERSISTENT_NOTIFICATION
                    )
                },
            ): selector.BooleanSelector(),
            vol.Optional(
                CONF_MEDIA_PLAYER, description=_suggested(values, CONF_MEDIA_PLAYER)
            ): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="media_player")
            ),
            vol.Optional(
                CONF_ANNOUNCE_ENTITY, description=_suggested(values, CONF_ANNOUNCE_ENTITY)
            ): selector.EntitySelector(selector.EntitySelectorConfig(domain="notify")),
            **{
                vol.Optional(key, description=_suggested(values, key)): (
                    selector.TextSelector()
                )
                for key in (CONF_SOUND_OK, CONF_SOUND_UNKNOWN, CONF_SOUND_ERROR)
            },
        }
    )


def _pantry_schema(values: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Optional(
                CONF_PANTRY_ENABLED,
                description={"suggested_value": values.get(CONF_PANTRY_ENABLED, False)},
            ): selector.BooleanSelector(),
            vol.Optional(
                CONF_COMPLETE_ON_RESTOCK,
                description={
                    "suggested_value": values.get(
                        CONF_COMPLETE_ON_RESTOCK, DEFAULT_COMPLETE_ON_RESTOCK
                    )
                },
            ): selector.BooleanSelector(),
            vol.Optional(
                CONF_REQUIRE_MODE,
                description={"suggested_value": values.get(CONF_REQUIRE_MODE, False)},
            ): selector.BooleanSelector(),
            vol.Optional(
                CONF_MODE_TIMEOUT,
                description={
                    "suggested_value": values.get(
                        CONF_MODE_TIMEOUT, DEFAULT_MODE_TIMEOUT
                    )
                },
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=1,
                    max=120,
                    step=1,
                    unit_of_measurement="min",
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Optional(
                CONF_STORAGE, description=_suggested(values, CONF_STORAGE)
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(STORAGES),
                    translation_key="storage",
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Optional(
                CONF_DEFAULT_MIN_STOCK,
                description={
                    "suggested_value": values.get(
                        CONF_DEFAULT_MIN_STOCK, DEFAULT_MIN_STOCK
                    )
                },
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0, max=100, step=1, mode=selector.NumberSelectorMode.BOX
                )
            ),
        }
    )


def _options_schema(hass: HomeAssistant, values: dict[str, Any]) -> dict:
    return {
        vol.Required(
            CONF_TODO_ENTITY, default=values.get(CONF_TODO_ENTITY, vol.UNDEFINED)
        ): selector.EntitySelector(selector.EntitySelectorConfig(domain="todo")),
        vol.Optional(
            CONF_DEVICE_FILTER,
            description={"suggested_value": values.get(CONF_DEVICE_FILTER, "")},
        ): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=_known_devices(hass), custom_value=True
            )
        ),
        vol.Required(
            CONF_SOURCES, default=values.get(CONF_SOURCES, ALL_SOURCES)
        ): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=ALL_SOURCES,
                multiple=True,
                translation_key=CONF_SOURCES,
            )
        ),
        vol.Required(
            CONF_DUPLICATE_WINDOW,
            default=values.get(CONF_DUPLICATE_WINDOW, DEFAULT_DUPLICATE_WINDOW),
        ): selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=0,
                max=600,
                step=1,
                unit_of_measurement="s",
                mode=selector.NumberSelectorMode.BOX,
            )
        ),
        vol.Required(
            CONF_SKIP_IF_ON_LIST,
            default=values.get(CONF_SKIP_IF_ON_LIST, DEFAULT_SKIP_IF_ON_LIST),
        ): selector.BooleanSelector(),
        vol.Required(
            CONF_INCLUDE_BRAND,
            default=values.get(CONF_INCLUDE_BRAND, DEFAULT_INCLUDE_BRAND),
        ): selector.BooleanSelector(),
        vol.Required(
            CONF_UNKNOWN_MODE,
            default=values.get(CONF_UNKNOWN_MODE, DEFAULT_UNKNOWN_MODE),
        ): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=UNKNOWN_MODES, translation_key=CONF_UNKNOWN_MODE
            )
        ),
        vol.Optional(
            "ai_task_entity", description=_suggested(values, "ai_task_entity")
        ): selector.EntitySelector(selector.EntitySelectorConfig(domain="ai_task")),
        vol.Optional(CONF_FEEDBACK, default={}): section(
            _feedback_schema(hass, values), {"collapsed": True}
        ),
        vol.Optional(CONF_PANTRY, default={}): section(
            _pantry_schema(values), {"collapsed": True}
        ),
    }


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    """Flatten sections and normalise values."""
    data = dict(user_input)
    for name, keys in SECTIONS.items():
        sub = data.pop(name, None) or {}
        for key in keys:
            if key in sub:
                data[key] = sub[key]
    for key in (CONF_ANNOUNCE_ENTITY, CONF_MEDIA_PLAYER, CONF_SOUND_OK, CONF_SOUND_UNKNOWN, CONF_SOUND_ERROR):
        data[key] = (data.get(key) or "").strip() or None
    data["ai_task_entity"] = data.get("ai_task_entity") or None
    data[CONF_NOTIFY_TARGETS] = list(data.get(CONF_NOTIFY_TARGETS) or [])
    if CONF_DEFAULT_MIN_STOCK in data:
        data[CONF_DEFAULT_MIN_STOCK] = int(data[CONF_DEFAULT_MIN_STOCK])
    data[CONF_STORAGE] = data.get(CONF_STORAGE) or None
    if CONF_MODE_TIMEOUT in data:
        data[CONF_MODE_TIMEOUT] = int(data[CONF_MODE_TIMEOUT])
    data[CONF_DEVICE_FILTER] = (data.get(CONF_DEVICE_FILTER) or "").strip()
    data[CONF_DUPLICATE_WINDOW] = int(data[CONF_DUPLICATE_WINDOW])
    return data


class Scan2ListConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a scanner."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Name, input, target list and lookup options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if not user_input.get(CONF_SOURCES):
                errors[CONF_SOURCES] = "no_sources"
            else:
                data = _clean(user_input)
                self._async_abort_entries_match(
                    {
                        CONF_INPUT: data[CONF_INPUT],
                        CONF_DEVICE_FILTER: data[CONF_DEVICE_FILTER],
                        CONF_TODO_ENTITY: data[CONF_TODO_ENTITY],
                    }
                )
                title = data.pop(CONF_NAME)
                return self.async_create_entry(title=title, data=data)

        values = _clean(user_input) if user_input else {}
        schema = {
            vol.Required(
                CONF_NAME, default=values.get(CONF_NAME, "Scanner")
            ): selector.TextSelector(),
            vol.Required(
                CONF_INPUT, default=values.get(CONF_INPUT, INPUT_KEYBOARD_REMOTE)
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=INPUT_TYPES, translation_key=CONF_INPUT
                )
            ),
            **_options_schema(self.hass, values),
        }
        return self.async_show_form(
            step_id="user", data_schema=vol.Schema(schema), errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> Scan2ListOptionsFlow:
        """Options."""
        return Scan2ListOptionsFlow()


class Scan2ListOptionsFlow(OptionsFlow):
    """Change list, device and lookup options of a scanner."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Edit options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if not user_input.get(CONF_SOURCES):
                errors[CONF_SOURCES] = "no_sources"
            else:
                return self.async_create_entry(data=_clean(user_input))
        values = {
            **self.config_entry.data,
            **self.config_entry.options,
            **(_clean(user_input) if user_input else {}),
        }
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(_options_schema(self.hass, values)),
            errors=errors,
        )
