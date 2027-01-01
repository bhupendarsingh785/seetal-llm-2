#!/usr/bin/env python3
"""tiny_tts.py — bahut chhota TTS (formant synth, 1 Jan 2027).

Research: di404/lvdou-tts = 89 KB model jo browser me offline chalta hai.
Hamara version: pure-python formant synth — koi model weights nahi (code hi <10 KB).

    python3 scripts/tiny_tts.py "नमस्ते" out.wav
    from tiny_tts import synth
    wav = synth("नमस्ते")   -> list[float] (-1..1)
"""
from __future__ import annotations

import argparse
import math
import struct
import wave

SR = 16000
# vowel formants (Hz): a, i, u, e, o
VOWELS = {"a": (730, 1090, 2440), "i": (270, 2290, 3010), "u": (300, 870, 2240),
          "e": (530, 1840, 2480), "o": (570, 840, 2410)}
MAP = {"अ": "a", "आ": "a", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ए": "e", "ऐ": "e",
       "ओ": "o", "औ": "o", "a": "a", "i": "i", "u": "u", "e": "e", "o": "o"}


def _env(n: int) -> list:
    """attack-decay envelope."""
    a = max(1, n // 10)
    return [min(1.0, i / a) * (1 - i / max(1, n)) for i in range(n)]


def synth(text: str, dur: float = 0.12) -> list:
    """text -> float samples (-1..1). Har syllable = formant burst."""
    out = []
    n = int(SR * dur)
    for ch in (text or ""):
        v = MAP.get(ch.lower()) or MAP.get(ch)
        if not v:
            out.extend([0.0] * int(n * 0.3))     # gap
            continue
        f1, f2, f3 = VOWELS[v]
        e = _env(n)
        for i in range(n):
            t = i / SR
            s = (0.6 * math.sin(2 * math.pi * f1 * t)
                 + 0.3 * math.sin(2 * math.pi * f2 * t)
                 + 0.1 * math.sin(2 * math.pi * f3 * t))
            out.append(s * e[i] * 0.6)
    return out


def write_wav(samples: list, path: str) -> int:
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples))
    return len(samples)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("text"); ap.add_argument("out", nargs="?", default="tiny_tts.wav")
    a = ap.parse_args(argv)
    s = synth(a.text)
    n = write_wav(s, a.out)
    print("samples:", n, "->", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
