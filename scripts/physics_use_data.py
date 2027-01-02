#!/usr/bin/env python3
"""physics_use_data.py — physics ko KHUD use karna sikhane wala data (TIRE-style).

Research (TIRE, arXiv 2610.25134; PHYSICS NeurIPS 2025):
  - formula library (naam, equation, applicability) -> numerical instance -> **execution se
    nikla answer** (program se) -> wahi reference, hallucination nahi
  - problem: "ek car 5 s me 0 se 20 m/s... acceleration?" -> formula -> answer

    python3 scripts/physics_use_data.py --n 400
    -> data/physics-use-2027-01-02.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "physics-use-2027-01-02.jsonl")


def gen(n: int = 400, seed: int = 7) -> list:
    rnd = random.Random(seed)
    out = []

    def add(q, formula, steps, ans):
        out.append({"kind": "gyan", "topic": "physics-use", "date": "2027-01-02",
                    "q": q, "formula": formula, "steps": steps, "a": ans})

    for _ in range(n):
        k = rnd.randrange(8)
        if k == 0:                                   # v = u + a t
            u = rnd.randint(0, 20); a = rnd.randint(1, 5); t = rnd.randint(1, 10)
            v = u + a * t
            add(f"ek gaadi {u} m/s se chali aur {a} m/s² tez hui {t} s tak. aakhri speed?",
                "v = u + a·t", f"v = {u} + {a}×{t} = {v}", f"{v} m/s")
        elif k == 1:                                 # F = m a
            m = rnd.randint(1, 50); a = rnd.randint(1, 10)
            add(f"{m} kg dher par {a} m/s² ka acceleration dene ke liye kitna force?",
                "F = m·a", f"F = {m}×{a} = {m*a}", f"{m*a} N")
        elif k == 2:                                 # KE = 1/2 m v^2
            m = rnd.randint(1, 20); v = rnd.randint(2, 20)
            ke = 0.5 * m * v * v
            add(f"{m} kg ki cheez {v} m/s se chal rahi hai — kinetic energy?",
                "KE = ½·m·v²", f"KE = 0.5×{m}×{v}² = {ke}", f"{ke:g} J")
        elif k == 3:                                 # PE = m g h
            m = rnd.randint(1, 20); h = rnd.randint(1, 30); g = 10
            add(f"{m} kg ka bora {h} m upar hai (g=10) — potential energy?",
                "PE = m·g·h", f"PE = {m}×10×{h} = {m*g*h}", f"{m*g*h} J")
        elif k == 4:                                 # Ohm V = I R
            i = rnd.randint(1, 10); r = rnd.randint(2, 100)
            add(f"{i} A current {r} Ω ke resistor me — voltage?",
                "V = I·R", f"V = {i}×{r} = {i*r}", f"{i*r} V")
        elif k == 5:                                 # speed = d / t
            d = rnd.randint(10, 500); t = rnd.randint(1, 20)
            add(f"{d} m ki doori {t} s me — speed?",
                "v = d / t", f"v = {d}/{t} = {d/t:.2f}", f"{d/t:.2f} m/s")
        elif k == 6:                                 # density = m / V
            m = rnd.randint(1, 100); v = rnd.randint(1, 20)
            add(f"{m} g ka mass, {v} cm³ volume — density?",
                "ρ = m / V", f"ρ = {m}/{v} = {m/v:.2f}", f"{m/v:.2f} g/cm³")
        else:                                        # wave v = f λ
            f = rnd.randint(1, 100); lam = rnd.randint(1, 10)
            add(f"wave ki frequency {f} Hz aur wavelength {lam} m — speed?",
                "v = f·λ", f"v = {f}×{lam} = {f*lam}", f"{f*lam} m/s")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=400)
    a = ap.parse_args(argv)
    rows = gen(a.n)
    with open(OUT, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("physics-use rows:", len(rows), "->", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
