"""Constants for Scan2List."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "scan2list"
VERSION: Final = "0.11.1"

# Config entry keys
CONF_TODO_ENTITY: Final = "todo_entity"
CONF_INPUT: Final = "input"
CONF_DEVICE_FILTER: Final = "device_filter"
CONF_SOURCES: Final = "sources"
CONF_DUPLICATE_WINDOW: Final = "duplicate_window"
CONF_SKIP_IF_ON_LIST: Final = "skip_if_on_list"
CONF_INCLUDE_BRAND: Final = "include_brand"
CONF_UNKNOWN_MODE: Final = "unknown_mode"
# Feedback (0.2)
CONF_FEEDBACK: Final = "feedback"
CONF_NOTIFY_TARGETS: Final = "notify_targets"
CONF_PERSISTENT_NOTIFICATION: Final = "persistent_notification"
CONF_MEDIA_PLAYER: Final = "media_player"
CONF_ANNOUNCE_ENTITY: Final = "announce_entity"
CONF_SOUND_OK: Final = "sound_ok"
CONF_SOUND_UNKNOWN: Final = "sound_unknown"
CONF_SOUND_ERROR: Final = "sound_error"
# Pantry
CONF_PANTRY: Final = "pantry"
CONF_PANTRY_ENABLED: Final = "pantry_enabled"
CONF_COMPLETE_ON_RESTOCK: Final = "complete_on_restock"
CONF_DEFAULT_MIN_STOCK: Final = "default_min_stock"
CONF_REQUIRE_MODE: Final = "require_mode"
CONF_MODE_TIMEOUT: Final = "mode_timeout"
AI_SHELF_BUFFER: Final = 0.10  # AI estimates are shortened by this share
QUANTITY_TIMEOUT: Final = 120  # seconds the "quantity for the next scan" stays armed
MAX_QUANTITY: Final = 99
CONF_STORAGE: Final = "scanner_storage"
STORAGES: Final = ("fridge", "pantry", "freezer")

SECTIONS: Final = {
    CONF_FEEDBACK: (
        CONF_NOTIFY_TARGETS,
        CONF_PERSISTENT_NOTIFICATION,
        CONF_MEDIA_PLAYER,
        CONF_ANNOUNCE_ENTITY,
        CONF_SOUND_OK,
        CONF_SOUND_UNKNOWN,
        CONF_SOUND_ERROR,
    ),
    CONF_PANTRY: (
        CONF_PANTRY_ENABLED,
        CONF_COMPLETE_ON_RESTOCK,
        CONF_DEFAULT_MIN_STOCK,
        CONF_REQUIRE_MODE,
        CONF_MODE_TIMEOUT,
        CONF_STORAGE,
    ),
}

MODE_CONSUME: Final = "consume"
MODE_RESTOCK: Final = "restock"
MODE_LOCKED: Final = "locked"
MODES: Final = [MODE_CONSUME, MODE_RESTOCK]
SCAN_MODES: Final = [*MODES, MODE_LOCKED]
CONTROL_CODES: Final = {
    "S2L-CONSUME": MODE_CONSUME,
    "S2L-RESTOCK": MODE_RESTOCK,
    "S2L-LOCK": MODE_LOCKED,
}
# Printable commands that are not mode switches (value = label key for the panel).
QUANTITY_CODES: Final = {"S2L-QTY-2": 2, "S2L-QTY-6": 6, "S2L-QTY-12": 12}
CODE_UNDO: Final = "S2L-UNDO"
CODE_INFO: Final = "S2L-INFO"
ACTION_LABELS: Final = {
    "S2L-QTY-2": "qty2",
    "S2L-QTY-6": "qty6",
    "S2L-QTY-12": "qty12",
    CODE_UNDO: "undo",
    CODE_INFO: "info",
}
INFO_WINDOW: Final = 60  # seconds the info code stays armed
UNDO_WINDOW: Final = 600  # seconds a booking can still be undone
DEFAULT_MODE_TIMEOUT: Final = 10

DEFAULT_PERSISTENT_NOTIFICATION: Final = True
DEFAULT_COMPLETE_ON_RESTOCK: Final = True
DEFAULT_MIN_STOCK: Final = 1

SOUNDS_URL: Final = "/scan2list/sounds"

INPUT_KEYBOARD_REMOTE: Final = "keyboard_remote"
INPUT_MANUAL: Final = "manual"
INPUT_TYPES: Final = [INPUT_KEYBOARD_REMOTE, INPUT_MANUAL]

UNKNOWN_ADD_PLACEHOLDER: Final = "add_placeholder"
UNKNOWN_IGNORE: Final = "ignore"
UNKNOWN_MODES: Final = [UNKNOWN_ADD_PLACEHOLDER, UNKNOWN_IGNORE]

# Open *Facts databases: key -> API base URL
SOURCE_FOOD: Final = "openfoodfacts"
SOURCE_BEAUTY: Final = "openbeautyfacts"
SOURCE_PETFOOD: Final = "openpetfoodfacts"
SOURCE_PRODUCTS: Final = "openproductsfacts"
SOURCE_URLS: Final = {
    SOURCE_FOOD: "https://world.openfoodfacts.org",
    SOURCE_BEAUTY: "https://world.openbeautyfacts.org",
    SOURCE_PETFOOD: "https://world.openpetfoodfacts.org",
    SOURCE_PRODUCTS: "https://world.openproductsfacts.org",
}
ALL_SOURCES: Final = list(SOURCE_URLS)

SOURCE_MANUAL: Final = "manual"

DEFAULT_DUPLICATE_WINDOW: Final = 5
DEFAULT_SKIP_IF_ON_LIST: Final = True
DEFAULT_INCLUDE_BRAND: Final = False
DEFAULT_UNKNOWN_MODE: Final = UNKNOWN_ADD_PLACEHOLDER

# Keyboard input: a barcode is complete on Enter, or after this pause
KEY_TIMEOUT: Final = 0.5
MIN_BARCODE_LENGTH: Final = 4

# Storage
STORAGE_KEY: Final = f"{DOMAIN}.products"
STORAGE_VERSION: Final = 1

# Events fired on the HA bus
EVENT_MODE_CHANGED: Final = f"{DOMAIN}_mode_changed"
EVENT_SCANNED: Final = f"{DOMAIN}_scanned"
EVENT_UNKNOWN: Final = f"{DOMAIN}_unknown_barcode"

# Services
SERVICE_SCAN: Final = "scan"
SERVICE_SET_PRODUCT: Final = "set_product"
SERVICE_DELETE_PRODUCT: Final = "delete_product"
SERVICE_SET_STOCK: Final = "set_stock"
SERVICE_ADD_BARCODE: Final = "add_barcode"
SERVICE_REMOVE_BARCODE: Final = "remove_barcode"
SERVICE_EXPORT: Final = "export_products"
SERVICE_IMPORT: Final = "import_products"

ATTR_BARCODE: Final = "barcode"
ATTR_NAME: Final = "name"
ATTR_BRAND: Final = "brand"
ATTR_CATEGORY: Final = "category"
ATTR_LOCATION: Final = "location"
ATTR_PRODUCT: Final = "product"
ATTR_CONFIG_ENTRY_ID: Final = "config_entry_id"
ATTR_MODE: Final = "mode"
ATTR_STOCK: Final = "stock"
ATTR_MIN_STOCK: Final = "min_stock"
ATTR_PATH: Final = "path"
ATTR_REPLACE: Final = "replace"

USER_AGENT: Final = (
    f"Scan2List/{VERSION} (Home Assistant integration; "
    "https://github.com/phx2k5/scan2list)"
)

UNKNOWN_LABEL: Final = {
    "de": "Unbekannt",
    "en": "Unknown",
}
# Wording used before 0.7.3 (full barcode); still recognised on existing lists.
LEGACY_UNKNOWN_LABEL: Final = ("Unbekanntes Produkt", "Unknown product")

UNKNOWN_MESSAGE: Final = {
    "de": (
        "Unbekannter Barcode {barcode} (Scanner {scanner}). Mit der Aktion "
        "scan2list.set_product kannst du einen Namen zuordnen."
    ),
    "en": (
        "Unknown barcode {barcode} (scanner {scanner}). Use the "
        "scan2list.set_product action to give it a name."
    ),
}
UNKNOWN_TITLE: Final = {
    "de": "Scan2List: unbekanntes Produkt",
    "en": "Scan2List: unknown product",
}

SIGNAL_DB_UPDATED: Final = f"{DOMAIN}_db_updated"

CARD_URL: Final = "/scan2list/scan2list-card.js"

PANEL_PATH: Final = "scan2list"
PANEL_URL: Final = "/scan2list/scan2list-panel.js"
WS_PRODUCTS: Final = f"{DOMAIN}/products"
DECODER_URL: Final = "/scan2list/scan2list-ean-decoder.js"

SHOPPING_CARD_URL: Final = "/scan2list/scan2list-shopping-card.js"

# Versioned frontend asset paths avoid reusing cached modules after updates.
FRONTEND_URL: Final = f"/scan2list/frontend/{VERSION}"
PANEL_COMPONENT: Final = "scan2list-panel-v2"
PANEL_ENTRY_URL: Final = f"{FRONTEND_URL}/panel-entry.js"
