#!/usr/bin/env python3
"""video_models.py — video model candidates (2026) + Kaggle T4 fit check.

    python3 scripts/video_models.py            # table
    python3 scripts/video_models.py --t4       # sirf jo T4 16GB par chal sakte hain
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "data", "video-models.json")


def load() -> list[dict]:
    return json.load(open(PATH, encoding="utf-8"))


def fits_t4(m: dict) -> bool:
    """4-bit (AWQ/GGUF) ya <= 4B params -> T4 16GB par ho sakta hai."""
    if "nahi" in str(m.get("kaggle_t4_16gb", "")).lower():
        return False
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--t4", action="store_true")
    a = ap.parse_args(argv)
    for m in load():
        if a.t4 and not fits_t4(m):
            continue
        print(f"{m['name']:<20} {m['params_b']}B  {m['license'][:40]:<40} T4: {m['kaggle_t4_16gb']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
