"""Generate the confirmation sounds in custom_components/scan2list/sounds.

Usage: python scripts/make_sounds.py custom_components/scan2list/sounds
"""

import math
import struct
import sys
import wave

RATE = 22050


def tone(freq, ms, vol=0.5):
    n = int(RATE * ms / 1000)
    fade = int(RATE * 0.008)
    out = []
    for i in range(n):
        env = min(1, i / fade, (n - i) / fade)
        out.append(vol * env * math.sin(2 * math.pi * freq * i / RATE))
    return out


def silence(ms):
    return [0.0] * int(RATE * ms / 1000)


sounds = {
    "ok": tone(880, 90) + silence(30) + tone(1320, 140),
    "unknown": tone(660, 140) + silence(60) + tone(440, 220),
    "error": tone(300, 180) + silence(60) + tone(300, 180),
}
for name, data in sounds.items():
    with wave.open(f"{sys.argv[1]}/{name}.wav", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(s * 32767)) for s in data))
