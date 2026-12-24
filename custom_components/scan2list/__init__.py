"""Scan2List: scan a barcode, put the product on a to-do list."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import timedelta
from functools import partial
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.components import panel_custom, websocket_api
from homeassistant.components.frontend import (
    DATA_PANELS,
    add_extra_js_url,
    async_remove_panel,
)
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import (
    Event,
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

from . import backup, settings
from .api import OpenFactsClient
from .barcode import normalize
from .categories import CATEGORIES, valid_rule
from .const import (
    ACTION_LABELS,
    ATTR_BARCODE,
    ATTR_BRAND,
    ATTR_CATEGORY,
    ATTR_CONFIG_ENTRY_ID,
    ATTR_LOCATION,
    ATTR_MIN_STOCK,
    ATTR_MODE,
    ATTR_NAME,
    ATTR_PATH,
    ATTR_PRODUCT,
    ATTR_REPLACE,
    ATTR_STOCK,
    CARD_URL,
    CONF_DEFAULT_MIN_STOCK,
    CONF_INCLUDE_BRAND,
    CONF_INPUT,
    CONTROL_CODES,
    DECODER_URL,
    DEFAULT_INCLUDE_BRAND,
    DEFAULT_MIN_STOCK,
    DOMAIN,
    FRONTEND_URL,
    INPUT_KEYBOARD_REMOTE,
    KEY_TIMEOUT,
    MODES,
    PANEL_COMPONENT,
    PANEL_ENTRY_URL,
    PANEL_PATH,
    PANEL_URL,
    SERVICE_ADD_BARCODE,
    SERVICE_DELETE_PRODUCT,
    SERVICE_EXPORT,
    SERVICE_IMPORT,
    SERVICE_REMOVE_BARCODE,
    SERVICE_SCAN,
    SERVICE_SET_PRODUCT,
    SERVICE_SET_STOCK,
    SHOPPING_CARD_URL,
    SIGNAL_DB_UPDATED,
    SOUNDS_URL,
    STORAGE_VERSION,
    VERSION,
    WS_PRODUCTS,
)
from .keyboard import KeyBuffer
from .processor import ScanProcessor, build_item_name
from .products import ProductDatabase
from .report import MODES as REPORT_MODES
from .report import build_report
from .shelf_life import (
    batch_info,
    days_left,
    estimate_days,
    expiring_qty,
    is_expiring,
    shelf_days,
    shelf_source,
    storage_of,
    typical_hold_days,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.NUMBER, Platform.SELECT, Platform.SENSOR]
DEFAULT_BACKUP_FILE = "scan2list_products.json"
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

EVENT_KEYBOARD_REMOTE = "keyboard_remote_command_received"

type Scan2ListConfigEntry = ConfigEntry[ScanProcessor]


@dataclass
class Scan2ListData:
    """Data shared by all scanners."""

    db: ProductDatabase
    client: OpenFactsClient
    key_buffer: KeyBuffer | None = None
    unsub: list = field(default_factory=list)


SCAN_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_BARCODE): cv.string,
        vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Optional(ATTR_MODE): vol.In(MODES),
    }
)
SET_PRODUCT_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_BARCODE): cv.string,
        vol.Required(ATTR_NAME): cv.string,
        vol.Optional(ATTR_BRAND): cv.string,
        vol.Optional(ATTR_CATEGORY): cv.string,
        vol.Optional(ATTR_LOCATION): cv.string,
        vol.Optional("category_rule"): cv.string,
        vol.Optional("shelf_days"): vol.All(
            vol.Coerce(int), vol.Range(min=0, max=3650)
        ),
    }
)
PANTRY_REPORT_SCHEMA = vol.Schema(
    {
        vol.Optional("what", default="summary"): vol.In(REPORT_MODES),
        vol.Optional("product"): cv.string,
        vol.Optional("max_items", default=6): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=30)
        ),
        vol.Optional("speak_entity"): cv.entity_id,
    }
)
SET_QUANTITY_SCHEMA = vol.Schema(
    {
        vol.Required("quantity"): vol.All(vol.Coerce(int), vol.Range(min=1, max=99)),
        vol.Optional("entry_id"): cv.string,
    }
)
SET_OPENED_SCHEMA = vol.Schema(
    {vol.Required(ATTR_BARCODE): cv.string, vol.Optional("opened", default=True): cv.boolean}
)
THAW_SCHEMA = vol.Schema({vol.Required(ATTR_BARCODE): cv.string})
UNDO_SCAN_SCHEMA = vol.Schema({vol.Required("id"): cv.string})
SET_EXPIRY_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_BARCODE): cv.string,
        vol.Optional("expires"): vol.Any(None, "", cv.date),
    }
)
SET_STORAGE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_BARCODE): cv.string,
        vol.Required("storage"): vol.In(["fridge", "pantry", "freezer"]),
    }
)
ADD_BARCODE_SCHEMA = vol.Schema(
    {vol.Required(ATTR_BARCODE): cv.string, vol.Required(ATTR_PRODUCT): cv.string}
)
REMOVE_BARCODE_SCHEMA = vol.Schema({vol.Required(ATTR_BARCODE): cv.string})
DELETE_PRODUCT_SCHEMA = vol.Schema({vol.Required(ATTR_BARCODE): cv.string})
SET_STOCK_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_BARCODE): cv.string,
        vol.Optional(ATTR_STOCK): vol.All(vol.Coerce(int), vol.Range(min=0)),
        vol.Optional(ATTR_MIN_STOCK): vol.All(vol.Coerce(int), vol.Range(min=0)),
    }
)
EXPORT_SCHEMA = vol.Schema(
    {vol.Optional(ATTR_PATH, default=DEFAULT_BACKUP_FILE): cv.string}
)
IMPORT_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_PATH, default=DEFAULT_BACKUP_FILE): cv.string,
        vol.Optional(ATTR_REPLACE, default=False): cv.boolean,
    }
)


def _backup_path(hass: HomeAssistant, raw: str) -> Path:
    """Resolve a backup path; only the config folder or allowed dirs."""
    path = Path(raw)
    if not path.is_absolute():
        path = Path(hass.config.path(raw))
    path = path.resolve()
    config_dir = Path(hass.config.config_dir).resolve()
    if path.is_relative_to(config_dir) or hass.config.is_allowed_path(str(path)):
        return path
    raise ServiceValidationError(
        translation_domain=DOMAIN,
        translation_key="path_not_allowed",
        translation_placeholders={"path": str(path)},
    )


def _loaded_processors(hass: HomeAssistant) -> list[ScanProcessor]:
    return [
        entry.runtime_data
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.state is ConfigEntryState.LOADED
    ]


@websocket_api.websocket_command({"type": "scan2list/settings"})
@websocket_api.require_admin
@callback
def ws_settings(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Settings of every scanner for the Scan2List page."""
    connection.send_result(
        msg["id"],
        {
            "fields": settings.public_fields(),
            "scanners": [
                {
                    "entry_id": entry.entry_id,
                    "title": entry.title,
                    "values": settings.current_values(entry),
                }
                for entry in hass.config_entries.async_entries(DOMAIN)
            ],
        },
    )


@websocket_api.websocket_command(
    {
        "type": "scan2list/set_settings",
        vol.Required("entry_id"): str,
        vol.Required("values"): dict,
    }
)
@websocket_api.require_admin
@callback
def ws_set_settings(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Save settings of one scanner (reloads it)."""
    entry = hass.config_entries.async_get_entry(msg["entry_id"])
    if entry is None or entry.domain != DOMAIN:
        connection.send_error(msg["id"], "not_found", "Unknown scanner")
        return
    try:
        clean = settings.clean_values(msg["values"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_format", str(err))
        return
    hass.config_entries.async_update_entry(entry, options={**entry.options, **clean})
    connection.send_result(msg["id"], {"values": settings.current_values(entry)})


@websocket_api.websocket_command({"type": WS_PRODUCTS})
@callback
def ws_products(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Send all products for the Scan2List panel."""
    data: Scan2ListData = hass.data[DOMAIN]
    processors = _loaded_processors(hass)
    default_min = DEFAULT_MIN_STOCK
    if processors:
        default_min = int(processors[0]._opt(CONF_DEFAULT_MIN_STOCK, DEFAULT_MIN_STOCK))
    registry = er.async_get(hass)
    products = [
        {
            "barcode": barcode,
            **item,
            "storage_effective": storage_of(item),
            "shelf_source": shelf_source(item),
            "shelf_days_estimate": estimate_days(
                item.get("category"), item.get("name"), storage_of(item)
            ),
            "shelf_days_effective": shelf_days(item),
            "days_left": days_left(item),
            "batches": batch_info(item),
            "expiring_qty": expiring_qty(item),
            "expiring": is_expiring(item),
            "typical_hold_days": typical_hold_days(item),
            "barcodes": data.db.barcodes_of(barcode),
            "shopping_names": list(
                dict.fromkeys(
                    build_item_name(item["name"], item.get("brand"), include_brand)
                    for include_brand in (False, True)
                )
            )
            if item.get("name")
            else [],
        }
        for barcode, item in data.db.products.items()
        if not item.get("alias_of")
    ]
    connection.send_result(
        msg["id"],
        {
            "products": products,
            "frontend_version": VERSION,
            "default_min_stock": default_min,
            "categories": list(CATEGORIES),
            "control_codes": {**CONTROL_CODES, **ACTION_LABELS},
            "history": [
                {k: v for k, v in h.items() if k not in ("snap", "after")}
                for h in data.db.history
            ],
            "scanners": [
                {
                    "entry_id": p.entry.entry_id,
                    "title": p.entry.title,
                    "todo_entity": p.todo_entity,
                    "pantry": p.pantry_enabled,
                    "mode": p.mode,
                    "require_mode": p.require_mode,
                    "mode_timeout": p.mode_timeout,
                    "mode_expires_at": p.mode_expires_at.isoformat()
                    if p.mode_expires_at
                    else None,
                    "mode_entity": registry.async_get_entity_id(
                        "select", DOMAIN, f"{p.entry.entry_id}_mode"
                    ),
                }
                for p in processors
            ],
        },
    )


def _is_scan2list_panel(panel) -> bool:
    """Identify only Scan2List-owned panel registrations."""
    custom = (panel.config or {}).get("_panel_custom", {})
    return custom.get("name") in {"scan2list-panel", PANEL_COMPONENT} and str(
        custom.get("module_url", "")
    ).startswith("/scan2list/")


async def _async_register_panel(hass: HomeAssistant) -> None:
    """Show Scan2List in the sidebar while a scanner is set up."""
    existing = hass.data.get(DATA_PANELS, {}).get(PANEL_PATH)
    if existing is not None:
        custom = (existing.config or {}).get("_panel_custom", {})
        if (
            custom.get("name") == PANEL_COMPONENT
            and custom.get("module_url") == PANEL_ENTRY_URL
        ):
            return
        if not _is_scan2list_panel(existing):
            _LOGGER.warning(
                "Cannot register Scan2List: panel path %s is already in use", PANEL_PATH
            )
            return
        # Replace an older Scan2List registration, not a user's unrelated panel.
        async_remove_panel(hass, PANEL_PATH)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_PATH,
        webcomponent_name=PANEL_COMPONENT,
        sidebar_title="Scan2List",
        sidebar_icon="mdi:barcode-scan",
        module_url=PANEL_ENTRY_URL,
        config={"scan2list_version": VERSION},
        embed_iframe=False,
        require_admin=False,
    )


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the shared product database and services."""
    db = ProductDatabase(hass)
    await db.async_load()
    data = Scan2ListData(db=db, client=OpenFactsClient(async_get_clientsession(hass)))
    hass.data[DOMAIN] = data
    here = Path(__file__).parent
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(SOUNDS_URL, str(here / "sounds"), True),
            StaticPathConfig(CARD_URL, str(here / "www" / "scan2list-card.js"), False),
            StaticPathConfig(
                PANEL_URL, str(here / "www" / "scan2list-panel.js"), False
            ),
            StaticPathConfig(
                SHOPPING_CARD_URL,
                str(here / "www" / "scan2list-shopping-card.js"),
                False,
            ),
            StaticPathConfig(DECODER_URL, str(here / "www" / "ean-decoder.js"), False),
            StaticPathConfig(FRONTEND_URL, str(here / "www"), False),
        ]
    )
    # Load the scan card in every dashboard, no Lovelace resource needed
    add_extra_js_url(hass, f"{FRONTEND_URL}/scan2list-card.js")
    add_extra_js_url(hass, f"{FRONTEND_URL}/scan2list-shopping-card.js")

    websocket_api.async_register_command(hass, ws_products)
    websocket_api.async_register_command(hass, ws_settings)
    websocket_api.async_register_command(hass, ws_set_settings)

    @callback
    def _db_changed() -> None:
        async_dispatcher_send(hass, SIGNAL_DB_UPDATED)

    @callback
    def _on_barcode(barcode: str, device: str) -> None:
        name, _, descriptor = device.partition("\n")
        matches = [
            processor
            for processor in _loaded_processors(hass)
            if processor.entry.data.get(CONF_INPUT) == INPUT_KEYBOARD_REMOTE
            and processor.matches_device(name, descriptor)
        ]
        # Prefer an explicit device binding over an unfiltered fallback.
        matches = [p for p in matches if p.device_filter] or matches
        if len(matches) == 1:
            hass.async_create_task(matches[0].async_handle(barcode, name))
        elif matches:
            _LOGGER.warning(
                "Ambiguous scanner device %s; configure distinct device filters", name
            )

    data.key_buffer = KeyBuffer(_on_barcode)

    @callback
    def _on_key(event: Event) -> None:
        if event.data.get("type", "key_up") not in ("key_up", None):
            return
        key_code = event.data.get("key_code")
        if not isinstance(key_code, int):
            return
        device = f"{event.data.get('device_name') or ''}\n{event.data.get('device_descriptor') or ''}"
        data.key_buffer.feed(device, key_code)

    data.unsub.append(hass.bus.async_listen(EVENT_KEYBOARD_REMOTE, _on_key))
    data.unsub.append(
        async_track_time_interval(
            hass,
            lambda _now: data.key_buffer.flush_stale(),
            timedelta(seconds=KEY_TIMEOUT),
        )
    )

    async def _scan(call: ServiceCall) -> ServiceResponse:
        processors = _loaded_processors(hass)
        if entry_id := call.data.get(ATTR_CONFIG_ENTRY_ID):
            processors = [p for p in processors if p.entry.entry_id == entry_id]
        if not processors:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="no_scanner"
            )
        result = await processors[0].async_handle(
            call.data[ATTR_BARCODE], "service", call.data.get(ATTR_MODE)
        )
        return result.as_dict() if result else {}

    async def _set_product(call: ServiceCall) -> None:
        barcode = normalize(call.data[ATTR_BARCODE])
        rule = call.data.get("category_rule")
        if rule is not None:
            rule = rule.strip()
            if rule and (
                call.data.get(ATTR_CATEGORY) not in CATEGORIES
                or not valid_rule(rule, call.data[ATTR_NAME], call.data.get(ATTR_BRAND))
            ):
                raise ServiceValidationError(
                    translation_domain=DOMAIN, translation_key="invalid_category_rule"
                )
        db.set_manual(
            barcode,
            call.data[ATTR_NAME].strip(),
            (call.data.get(ATTR_BRAND) or "").strip() or None,
        )
        if ATTR_CATEGORY in call.data or ATTR_LOCATION in call.data:
            db.set_details(
                barcode, call.data.get(ATTR_CATEGORY), call.data.get(ATTR_LOCATION)
            )
        if rule is not None:
            db.set_category_rule(barcode, rule)
        elif ATTR_CATEGORY in call.data:
            db.set_category_rule(barcode, "")
        if "shelf_days" in call.data:
            db.set_shelf_days(barcode, call.data["shelf_days"])
        for proc in _loaded_processors(hass):
            new_item = build_item_name(
                call.data[ATTR_NAME].strip(),
                (call.data.get(ATTR_BRAND) or "").strip() or None,
                bool(proc._opt(CONF_INCLUDE_BRAND, DEFAULT_INCLUDE_BRAND)),
            )
            try:
                await proc.async_rename_unknown(barcode, new_item)
            except (HomeAssistantError, ValueError) as err:
                _LOGGER.warning("Could not rename the list entry: %s", err)
        db.set_list_item(barcode, None)
        _db_changed()

    async def _pantry_report(call: ServiceCall) -> ServiceResponse:
        procs = _loaded_processors(hass)
        default_min = DEFAULT_MIN_STOCK
        if procs:
            default_min = int(procs[0]._opt(CONF_DEFAULT_MIN_STOCK, DEFAULT_MIN_STOCK))
        text, count = build_report(
            db.products,
            call.data["what"],
            hass.config.language,
            default_min,
            call.data["max_items"],
            call.data.get("product"),
        )
        if entity := call.data.get("speak_entity"):
            await hass.services.async_call(
                "notify",
                "send_message",
                {"entity_id": entity, "message": text},
                blocking=True,
            )
        return {"text": text, "count": count}

    async def _set_quantity(call: ServiceCall) -> None:
        procs = _loaded_processors(hass)
        if wanted := call.data.get("entry_id"):
            procs = [p for p in procs if p.entry.entry_id == wanted]
        if not procs:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="no_scanner"
            )
        for proc in procs:
            proc.set_next_quantity(call.data["quantity"])

    async def _set_opened(call: ServiceCall) -> None:
        barcode = normalize(call.data[ATTR_BARCODE])
        if not db.set_opened(barcode, call.data["opened"]):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="no_stock",
                translation_placeholders={"barcode": barcode},
            )
        _db_changed()

    async def _thaw(call: ServiceCall) -> None:
        barcode = normalize(call.data[ATTR_BARCODE])
        if not db.thaw(barcode):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="not_frozen",
                translation_placeholders={"barcode": barcode},
            )
        _db_changed()

    async def _undo_scan(call: ServiceCall) -> None:
        rec = db.get_history(call.data["id"])
        procs = _loaded_processors(hass)
        if rec is None or rec["undone"] or not procs:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="cannot_cancel"
            )
        proc = next(
            (p for p in procs if p.entry.entry_id == rec.get("entry_id")), procs[0]
        )
        await proc.async_revert({**rec, "hid": rec["id"]})
        _db_changed()

    async def _set_expiry(call: ServiceCall) -> None:
        barcode = normalize(call.data[ATTR_BARCODE])
        expires = call.data.get("expires")
        text = expires.isoformat() if expires else None
        if not db.set_expiry(barcode, text):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="no_stock",
                translation_placeholders={"barcode": barcode},
            )
        _db_changed()

    async def _set_storage(call: ServiceCall) -> None:
        barcode = normalize(call.data[ATTR_BARCODE])
        if not db.get(barcode):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_barcode",
                translation_placeholders={"barcode": barcode},
            )
        db.set_storage(barcode, call.data["storage"])
        for proc in _loaded_processors(hass):
            proc.schedule_ai_shelf(barcode)
        _db_changed()

    async def _add_barcode(call: ServiceCall) -> None:
        alias = normalize(call.data[ATTR_BARCODE])
        product = normalize(call.data[ATTR_PRODUCT])
        try:
            db.add_alias(alias, product)
        except KeyError as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_barcode",
                translation_placeholders={"barcode": product},
            ) from err
        _db_changed()

    async def _remove_barcode(call: ServiceCall) -> None:
        if not db.remove_alias(normalize(call.data[ATTR_BARCODE])):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="not_an_alias",
                translation_placeholders={"barcode": call.data[ATTR_BARCODE]},
            )
        _db_changed()

    async def _set_stock(call: ServiceCall) -> None:
        barcode = normalize(call.data[ATTR_BARCODE])
        if ATTR_STOCK not in call.data and ATTR_MIN_STOCK not in call.data:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="stock_missing"
            )
        current = (db.get(barcode) or {}).get("stock")
        db.set_stock(
            barcode, call.data.get(ATTR_STOCK, current), call.data.get(ATTR_MIN_STOCK)
        )
        _db_changed()

    async def _auto_backup(force: bool = False, tag: str = "") -> None:
        folder = Path(hass.config.path(backup.BACKUP_DIR))
        try:
            await hass.async_add_executor_job(
                partial(
                    backup.auto_backup,
                    db.export()["products"],
                    folder,
                    STORAGE_VERSION,
                    dt_util.now(),
                    force=force,
                    tag=tag,
                )
            )
        except OSError as err:
            _LOGGER.warning("Scan2List automatic backup failed: %s", err)

    async def _scheduled_backup(_now: Any = None) -> None:
        await _auto_backup()

    async_track_time_interval(hass, _scheduled_backup, timedelta(days=1))
    hass.async_create_task(_scheduled_backup())

    async def _export(call: ServiceCall) -> ServiceResponse:
        path = _backup_path(hass, call.data[ATTR_PATH])
        products = db.export()["products"]
        await hass.async_add_executor_job(backup.dump, products, path, STORAGE_VERSION)
        return {"path": str(path), "count": len(products)}

    async def _import(call: ServiceCall) -> ServiceResponse:
        path = _backup_path(hass, call.data[ATTR_PATH])
        if call.data[ATTR_REPLACE]:
            await _auto_backup(force=True, tag="_before_import")
        try:
            products = await hass.async_add_executor_job(backup.load, path)
            count = db.import_products(products, call.data[ATTR_REPLACE])
        except (OSError, ValueError) as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="import_failed",
                translation_placeholders={"path": str(path), "error": str(err)},
            ) from err
        _db_changed()
        return {"path": str(path), "count": count}

    async def _delete_product(call: ServiceCall) -> None:
        if not db.delete(normalize(call.data[ATTR_BARCODE])):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_barcode",
                translation_placeholders={"barcode": call.data[ATTR_BARCODE]},
            )
        _db_changed()

    hass.services.async_register(
        DOMAIN,
        SERVICE_SCAN,
        _scan,
        schema=SCAN_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_SET_PRODUCT, _set_product, schema=SET_PRODUCT_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_DELETE_PRODUCT, _delete_product, schema=DELETE_PRODUCT_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_SET_STOCK, _set_stock, schema=SET_STOCK_SCHEMA
    )
    hass.services.async_register(
        DOMAIN,
        "pantry_report",
        _pantry_report,
        schema=PANTRY_REPORT_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, "set_quantity", _set_quantity, schema=SET_QUANTITY_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, "set_opened", _set_opened, schema=SET_OPENED_SCHEMA
    )
    hass.services.async_register(DOMAIN, "thaw", _thaw, schema=THAW_SCHEMA)
    hass.services.async_register(
        DOMAIN, "undo_scan", _undo_scan, schema=UNDO_SCAN_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, "set_expiry", _set_expiry, schema=SET_EXPIRY_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, "set_storage", _set_storage, schema=SET_STORAGE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_ADD_BARCODE, _add_barcode, schema=ADD_BARCODE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_REMOVE_BARCODE, _remove_barcode, schema=REMOVE_BARCODE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_EXPORT,
        _export,
        schema=EXPORT_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_IMPORT,
        _import,
        schema=IMPORT_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: Scan2ListConfigEntry) -> bool:
    """Set up one scanner."""
    data: Scan2ListData = hass.data[DOMAIN]
    entry.runtime_data = ScanProcessor(hass, entry, data.db, data.client)
    entry.async_on_unload(entry.runtime_data.cancel_mode_timer)
    entry.async_on_unload(entry.runtime_data.cancel_quantity_timer)
    await _async_register_panel(hass)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: Scan2ListConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: Scan2ListConfigEntry) -> bool:
    """Unload one scanner."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await hass.data[DOMAIN].db.async_save_now()
        remaining = [
            e
            for e in hass.config_entries.async_entries(DOMAIN)
            if e.entry_id != entry.entry_id and e.state is ConfigEntryState.LOADED
        ]
        if not remaining:
            panel = hass.data.get(DATA_PANELS, {}).get(PANEL_PATH)
            if panel is not None and _is_scan2list_panel(panel):
                async_remove_panel(hass, PANEL_PATH, warn_if_unknown=False)
    return unloaded
