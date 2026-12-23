"""Turn keyboard_remote key events into barcodes."""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field

from .const import KEY_TIMEOUT, MIN_BARCODE_LENGTH

# Linux evdev key codes (linux/input-event-codes.h)
KEY_ENTER = 28
KEY_KPENTER = 96
KEY_TAB = 15

KEY_CHARS: dict[int, str] = {
    # Number row
    2: "1",
    3: "2",
    4: "3",
    5: "4",
    6: "5",
    7: "6",
    8: "7",
    9: "8",
    10: "9",
    11: "0",
    # Keypad
    79: "1",
    80: "2",
    81: "3",
    75: "4",
    76: "5",
    77: "6",
    71: "7",
    72: "8",
    73: "9",
    82: "0",
    # Letters (Code 39/128 codes); case is not tracked
    16: "Q",
    17: "W",
    18: "E",
    19: "R",
    20: "T",
    21: "Y",
    22: "U",
    23: "I",
    24: "O",
    25: "P",
    30: "A",
    31: "S",
    32: "D",
    33: "F",
    34: "G",
    35: "H",
    36: "J",
    37: "K",
    38: "L",
    44: "Z",
    45: "X",
    46: "C",
    47: "V",
    48: "B",
    49: "N",
    50: "M",
    12: "-",
    74: "-",
}
TERMINATORS = {KEY_ENTER, KEY_KPENTER, KEY_TAB}


@dataclass
class _DeviceBuffer:
    chars: list[str] = field(default_factory=list)
    last: float = 0.0


class KeyBuffer:
    """Collect key codes per input device until Enter (or a pause)."""

    def __init__(
        self,
        on_barcode: Callable[[str, str], None],
        timeout: float = KEY_TIMEOUT,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Init with a callback taking (barcode, device)."""
        self._on_barcode = on_barcode
        self._timeout = timeout
        self._clock = clock
        self._buffers: dict[str, _DeviceBuffer] = {}

    def feed(self, device: str, key_code: int) -> None:
        """Feed one key press from a device."""
        now = self._clock()
        buf = self._buffers.setdefault(device, _DeviceBuffer())
        if buf.chars and now - buf.last > self._timeout:
            # Pause between keys: the previous input was not a scan
            self._flush(device, buf)
        buf.last = now
        if key_code in TERMINATORS:
            self._flush(device, buf)
            return
        if (char := KEY_CHARS.get(key_code)) is not None:
            buf.chars.append(char)

    def flush_stale(self) -> None:
        """Emit buffers that ended without Enter (scanner without suffix)."""
        now = self._clock()
        for device, buf in self._buffers.items():
            if buf.chars and now - buf.last > self._timeout:
                self._flush(device, buf)

    def _flush(self, device: str, buf: _DeviceBuffer) -> None:
        code = "".join(buf.chars)
        buf.chars.clear()
        if len(code) >= MIN_BARCODE_LENGTH:
            self._on_barcode(code, device)
