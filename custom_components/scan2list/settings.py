"""Scanner settings that can be edited on the Scan2List page.

One list describes every field, so the page and the server validation agree.
"""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry

from .const import (
    CONF_ANNOUNCE_ENTITY,
    CONF_COMPLETE_ON_RESTOCK,
    CONF_DEFAULT_MIN_STOCK,
    CONF_DEVICE_FILTER,
    CONF_DUPLICATE_WINDOW,
    CONF_INCLUDE_BRAND,
    CONF_MEDIA_PLAYER,
    CONF_MODE_TIMEOUT,
    CONF_PANTRY_ENABLED,
    CONF_PERSISTENT_NOTIFICATION,
    CONF_REQUIRE_MODE,
    CONF_SKIP_IF_ON_LIST,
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
    STORAGES,
    UNKNOWN_MODES,
)

AI_TASK = "ai_task_entity"

# key, kind, group, default, extras
FIELDS: tuple[dict[str, Any], ...] = (
    {
        "key": CONF_TODO_ENTITY,
        "kind": "entity",
        "group": "list",
        "domain": "todo",
        "required": True,
    },
    {"key": CONF_DEVICE_FILTER, "kind": "text", "group": "list", "default": ""},
    {
        "key": CONF_DUPLICATE_WINDOW,
        "kind": "int",
        "group": "list",
        "default": DEFAULT_DUPLICATE_WINDOW,
        "min": 0,
        "max": 600,
    },
    {
        "key": CONF_SKIP_IF_ON_LIST,
        "kind": "bool",
        "group": "list",
        "default": DEFAULT_SKIP_IF_ON_LIST,
    },
    {
        "key": CONF_INCLUDE_BRAND,
        "kind": "bool",
        "group": "list",
        "default": DEFAULT_INCLUDE_BRAND,
    },
    {
        "key": CONF_UNKNOWN_MODE,
        "kind": "select",
        "group": "list",
        "default": DEFAULT_UNKNOWN_MODE,
        "options": list(UNKNOWN_MODES),
    },
    {
        "key": CONF_ANNOUNCE_ENTITY,
        "kind": "entity",
        "group": "feedback",
        "domain": "notify",
    },
    {
        "key": CONF_MEDIA_PLAYER,
        "kind": "entity",
        "group": "feedback",
        "domain": "media_player",
    },
    {
        "key": CONF_PERSISTENT_NOTIFICATION,
        "kind": "bool",
        "group": "feedback",
        "default": DEFAULT_PERSISTENT_NOTIFICATION,
    },
    {"key": AI_TASK, "kind": "entity", "group": "ai", "domain": "ai_task"},
    {"key": CONF_PANTRY_ENABLED, "kind": "bool", "group": "pantry", "default": False},
    {
        "key": CONF_COMPLETE_ON_RESTOCK,
        "kind": "bool",
        "group": "pantry",
        "default": DEFAULT_COMPLETE_ON_RESTOCK,
    },
    {
        "key": CONF_DEFAULT_MIN_STOCK,
        "kind": "int",
        "group": "pantry",
        "default": DEFAULT_MIN_STOCK,
        "min": 0,
        "max": 100,
    },
    {
        "key": CONF_STORAGE,
        "kind": "select",
        "group": "pantry",
        "default": None,
        "options": list(STORAGES),
        "empty": True,
    },
    {"key": CONF_REQUIRE_MODE, "kind": "bool", "group": "pantry", "default": False},
    {
        "key": CONF_MODE_TIMEOUT,
        "kind": "int",
        "group": "pantry",
        "default": DEFAULT_MODE_TIMEOUT,
        "min": 1,
        "max": 120,
    },
)
BY_KEY = {field["key"]: field for field in FIELDS}


def current_values(entry: ConfigEntry) -> dict[str, Any]:
    """Effective value of every field (options, then data, then default)."""
    values = {}
    for field in FIELDS:
        key = field["key"]
        if key in entry.options:
            values[key] = entry.options[key]
        else:
            values[key] = entry.data.get(key, field.get("default"))
    return values


def clean_values(raw: dict[str, Any]) -> dict[str, Any]:
    """Validate and coerce submitted values; unknown keys are rejected."""
    clean: dict[str, Any] = {}
    for key, value in raw.items():
        field = BY_KEY.get(key)
        if field is None:
            raise ValueError(f"unknown setting {key}")
        kind = field["kind"]
        if kind == "bool":
            if not isinstance(value, bool):
                raise ValueError(f"{key}: expected true/false")
            clean[key] = value
        elif kind == "int":
            if isinstance(value, bool) or not isinstance(value, int | float):
                raise ValueError(f"{key}: expected a number")
            number = int(value)
            if not field["min"] <= number <= field["max"]:
                raise ValueError(f"{key}: out of range")
            clean[key] = number
        elif kind == "select":
            if value in (None, "") and field.get("empty"):
                clean[key] = None
            elif value in field["options"]:
                clean[key] = value
            else:
                raise ValueError(f"{key}: invalid option")
        elif kind == "entity":
            text = (
                (value or "").strip()
                if isinstance(value, str) or value is None
                else None
            )
            if text is None:
                raise ValueError(f"{key}: expected an entity id")
            if not text:
                if field.get("required"):
                    raise ValueError(f"{key}: required")
                clean[key] = None
            elif text.split(".", 1)[0] != field["domain"] or "." not in text:
                raise ValueError(f"{key}: must be a {field['domain']} entity")
            else:
                clean[key] = text
        else:  # text
            if not isinstance(value, str):
                raise ValueError(f"{key}: expected text")
            clean[key] = value.strip()
    return clean


def public_fields() -> list[dict[str, Any]]:
    """Field metadata for the page."""
    return [dict(field) for field in FIELDS]
