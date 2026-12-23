"""Physical keyboard scans, safety mode, timeout and scanner isolation."""

from datetime import timedelta

from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.scan2list.const import DOMAIN, EVENT_MODE_CHANGED
from custom_components.scan2list.keyboard import KEY_CHARS
from tests.test_integration import OFF, _items, _setup

MILK = "4006381333931"


async def _physical(hass, code, name="Netum"):
    keys = {value: key for key, value in KEY_CHARS.items()}
    for key in [*(keys[c] for c in code), 28]:
        hass.bus.async_fire(
            "keyboard_remote_command_received",
            {
                "key_code": key,
                "type": "key_up",
                "device_name": name,
                "device_descriptor": f"/dev/input/{name}",
            },
        )
    await hass.async_block_till_done()


async def test_safety_barcode_sessions(hass, shopping_list, aioclient_mock, freezer):
    aioclient_mock.get(
        OFF.format(MILK), json={"status": 1, "product": {"product_name": "Milch"}}
    )
    a = await _setup(
        hass,
        pantry_enabled=True,
        require_mode=True,
        mode_timeout=10,
        device_filter="Netum",
        duplicate_window=0,
    )
    b = await _setup(
        hass, pantry_enabled=True, require_mode=True, device_filter="Other"
    )
    proc, other = a.runtime_data, b.runtime_data
    changes = []
    hass.bus.async_listen(EVENT_MODE_CHANGED, changes.append)
    assert proc.mode == other.mode == "locked"
    await _physical(hass, MILK)
    assert proc.last_result.result == "mode_locked"
    assert aioclient_mock.call_count == 0
    assert await _items(hass) == []
    await _physical(hass, "S2L-RESTOCK")
    assert proc.mode == "restock" and other.mode == "locked"
    assert proc.last_result.result == "mode_changed"
    assert hass.data[DOMAIN].db.get("S2L-RESTOCK") is None
    first = proc.mode_expires_at
    assert first is not None
    freezer.move_to(first - timedelta(minutes=2))
    async_fire_time_changed(hass, first - timedelta(minutes=2))
    await _physical(hass, MILK)
    assert proc.last_result.stock == 1
    assert proc.mode_expires_at > first
    async_fire_time_changed(hass, first + timedelta(seconds=1))
    await hass.async_block_till_done()
    assert proc.mode == "restock"
    expiry = proc.mode_expires_at
    freezer.move_to(expiry + timedelta(seconds=1))
    async_fire_time_changed(hass, expiry + timedelta(seconds=1))
    await hass.async_block_till_done()
    assert proc.mode == "locked"
    assert changes[-1].data["reason"] == "timeout"
    await _physical(hass, "S2L-CONSUME")
    await _physical(hass, MILK)
    assert proc.last_result.stock == 0
    assert await _items(hass) == ["Milch"]
    await _physical(hass, "S2L-LOCK")
    assert proc.mode == "locked"
    await _physical(hass, MILK)
    assert proc.last_result.result == "mode_locked"


async def test_everyday_mode_and_reload(hass, shopping_list, freezer):
    e = await _setup(hass, pantry_enabled=True, device_filter="Netum")
    proc = e.runtime_data
    assert proc.mode == "consume"
    await _physical(hass, "S2L-RESTOCK")
    expiry = proc.mode_expires_at
    freezer.move_to(expiry + timedelta(seconds=1))
    async_fire_time_changed(hass, expiry + timedelta(seconds=1))
    await hass.async_block_till_done()
    assert proc.mode == "consume"
    await _physical(hass, "S2L-RESTOCK")
    assert await hass.config_entries.async_reload(e.entry_id)
    await hass.async_block_till_done()
    assert e.runtime_data.mode == "consume"
    assert proc.mode_expires_at is None


async def test_ambiguous_scanner_not_armed(hass, shopping_list):
    a = await _setup(hass, pantry_enabled=True, require_mode=True)
    b = await _setup(hass, pantry_enabled=True, require_mode=True)
    await _physical(hass, "S2L-RESTOCK")
    assert a.runtime_data.mode == b.runtime_data.mode == "locked"
