#!/usr/bin/env python3
"""voice_bhav_matrix.py — 72 voices x 11 bhav ka matrix.

Har voice har bhav bol sakti hai (script/character ke hisaab se bhav badalta hai).
Har (voice, bhav) ka apna prosody hota hai: speed, pitch, pause, intensity.

    python3 scripts/voice_bhav_matrix.py            # matrix banao + check
    python3 scripts/voice_bhav_matrix.py --check    # sirf check
"""
from __future__ import annotations
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "scripts"))
from seetal_tts.bhav import BHAVS, prosody
from voice_engine import load_voices, resolve_base_voice

OUT = os.path.join(ROOT, "data", "vaani-bhav-matrix.json")


def build() -> dict:
    vs = load_voices()
    rows = []
    for i, (vid, v) in enumerate(vs.items()):
        for b in BHAVS:
            rate_b, pitch_b = prosody(b)
            rows.append({
                "voice": vid,
                "bhav": b,
                "base_voice": resolve_base_voice(v, i),
                "gender": v.get("gender"),
                "speed": round((v.get("rate") or 1.0) * rate_b, 3),
                "pitch_st": round((v.get("pitch_st") or 0) + pitch_b, 2),
                "pause_s": 0.45 if b in ("shok", "chinta") else 0.28,
                "intensity_default": 1.0,
            })
    return {"voices": len(vs), "bhavs": BHAVS, "rows": rows, "count": len(rows)}


def check(d: dict) -> list[str]:
    probs = []
    if d["count"] != d["voices"] * len(BHAVS):
        probs.append(f"count {d['count']} != {d['voices']}x{len(BHAVS)}")
    keys = {(r["voice"], r["bhav"]) for r in d["rows"]}
    if len(keys) != d["count"]:
        probs.append("duplicate (voice,bhav)")
    missing = [v for v in d["bhavs"] if not any(r["bhav"] == v for r in d["rows"])]
    if missing:
        probs.append(f"missing bhav: {missing}")
    return probs


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    if "--check" in argv and os.path.exists(OUT):
        d = json.load(open(OUT, encoding="utf-8"))
    else:
        d = build()
        json.dump(d, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    probs = check(d)
    print(f"voices {d['voices']} x bhav {len(d['bhavs'])} = {d['count']} rows")
    if probs:
        print("FAIL:", probs); return 1
    print("BHAV MATRIX OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
