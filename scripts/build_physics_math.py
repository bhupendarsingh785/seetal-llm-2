#!/usr/bin/env python3
"""build_physics_math.py — भौतिकी + गणित ke सूत्रों ka training text.

    python3 scripts/build_physics_math.py
Output: data/hindi-physics-math.txt

Arjun: "physics maths, jo hamare pass nahin hai sab kuchh lao deep learning
deep research karke, fir trening kro acche se"

Source: system ka verified formula bank (physics.py + mathx.py — har formula
ka selftest hai). 24 Dec 2026 me 59 naye formula jode (28 physics + 31 maths)
aur 2 duplicate hataye (area_circle, volume_sphere physics me bhi the).
"""
from __future__ import annotations

import importlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "hindi-physics-math.txt")
BANK = os.environ.get("SEETAL_BANK", os.path.join(ROOT, "bank"))

ABHYAS_REPEAT = 150   # sab content lines barabar (behaviour ka sabak)

HINDI = {"physics": "भौतिकी", "mathx": "गणित"}


def load_bank(bank_dir):
    sys.path.insert(0, bank_dir)
    out = {}
    for mod in ("physics", "mathx"):
        m = importlib.import_module(mod)
        F = getattr(m, "F_", None) or getattr(m, "F", None)
        out[mod] = F
    return out


def build_text(bank):
    L = []
    L.append("# भौतिकी और गणित के सूत्र\n")
    L.append("हर सूत्र का नाम, मतलब और इकाई नीचे है। सब जाँचे हुए हैं।\n")

    content = []
    for mod, F in bank.items():
        hi = HINDI[mod]
        L.append(f"## {hi}\n")
        for name in sorted(F):
            _, unit, desc, _params = F[name]
            u = unit if unit and unit != "1 (dimensionless)" else "कोई नहीं"
            line = f"{hi}: {name} — {desc} | इकाई: {u}"
            L.append(line)
            content.append(line)
        L.append("")

    L.append("## अभ्यास — सभी पंक्तियाँ\n")
    for _ in range(ABHYAS_REPEAT):
        L.extend(content)
    L.append("")
    return "\n".join(L) + "\n", len(content)


def main():
    bank = load_bank(BANK)
    text, n = build_text(bank)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"likha: {OUT} ({len(text)} chars, {len(text.splitlines())} lines, {n} sutra)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
