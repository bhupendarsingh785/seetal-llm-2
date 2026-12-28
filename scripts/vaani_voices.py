#!/usr/bin/env python3
"""vaani_voices.py — VAANI ke character voices (kam se kam 30).

    python3 scripts/vaani_voices.py            # list
    python3 scripts/vaani_voices.py --check    # validation (>=30, unique, ranges)
    python3 scripts/vaani_voices.py sita       # ek character ki detail

Voice = teacher base + pitch_st (semitones) + rate + default bhav.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "data", "vaani-voices.json")
MIN_VOICES = 30
TEACHERS = {"kokoro", "piper", "prakriti", "tinyvoca"}
GENDERS = {"m", "f"}


def load(path: str = PATH) -> dict:
    return json.load(open(path, encoding="utf-8"))


def validate(data: dict) -> list[str]:
    """-> problems ki list (khali = sab theek)."""
    problems = []
    voices = data.get("voices", [])
    if len(voices) < MIN_VOICES:
        problems.append(f"voices {len(voices)} < {MIN_VOICES}")
    ids = [v.get("id") for v in voices]
    if len(ids) != len(set(ids)):
        problems.append("duplicate id")
    for v in voices:
        if v.get("gender") not in GENDERS:
            problems.append(f"gender galat: {v.get('id')}")
        if v.get("teacher") not in TEACHERS:
            problems.append(f"teacher galat: {v.get('id')}")
        if not (-6 <= float(v.get("pitch_st", 0)) <= 6):
            problems.append(f"pitch_st range: {v.get('id')}")
        if not (0.8 <= float(v.get("rate", 1)) <= 1.2):
            problems.append(f"rate range: {v.get('id')}")
        ay = v.get("age_years")
        if ay is None or not (5 <= float(ay) <= 90):
            problems.append(f"age_years range: {v.get('id')}")
    ages = [float(v.get("age_years", 0)) for v in voices]
    for band in (10, 18, 35, 60):
        if not any(abs(a - band) <= 4 for a in ages):
            problems.append(f"age band {band} missing")
    return problems


def find(vid: str, data: dict | None = None):
    data = data or load()
    for v in data["voices"]:
        if v["id"] == vid:
            return v
    return None


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    data = load()
    if a and a[0] == "--check":
        probs = validate(data)
        print("voices:", len(data["voices"]), "| problems:", len(probs))
        for p in probs:
            print(" -", p)
        return 1 if probs else 0
    if a:
        v = find(a[0], data)
        if not v:
            print("nahi mila:", a[0])
            return 1
        print(json.dumps(v, ensure_ascii=False, indent=1))
        return 0
    for v in data["voices"]:
        print(f"{v['id']:<14} {v['name']:<10} {v['gender']} {v['age']:<6} {v['teacher']}/{v['base_voice']} pitch {v['pitch_st']:+d} rate {v['rate']} bhav {v['bhav']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
