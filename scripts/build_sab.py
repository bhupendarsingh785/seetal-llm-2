#!/usr/bin/env python3
"""build_sab.py — SAB skill datasets ek training text me jodo.

    python3 scripts/build_sab.py
Output: data/hindi-sab.txt

Arjun: "Jo ek AI ko data chahiye vah data sabko le kar acche se train karo
ise, bekar ki chijon ko mat karna"

Pehle har skill alag fine-tune thi (varnmala.pt, bhavna.pt, behaviour.pt,
physics-math.pt) — koi ek model sab nahi jaanta tha. Ab sab ek saath:
varnmala + bhavna + behaviour + physics-math.
"""
from __future__ import annotations

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "hindi-sab.txt")

PARTS = [
    ("hindi-varnmala.txt", "हिंदी वर्णमाला"),
    ("hindi-bhavna.txt", "भावनाएँ और षड्रिपु"),
    ("hindi-behaviour.txt", "व्यवहार"),
    ("hindi-physics-math.txt", "भौतिकी और गणित"),
]


def build_text():
    L = ["# सब कुछ — एक साथ\n"]
    for fn, title in PARTS:
        p = os.path.join(ROOT, "data", fn)
        text = open(p, encoding="utf-8").read()
        L.append(f"\n# ===== {title} =====\n")
        L.append(text)
    return "\n".join(L)


def main():
    text = build_text()
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"likha: {OUT} ({len(text)} chars, {len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
