#!/usr/bin/env python3
"""fetch_sangraha.py — ai4bharat/sangraha (Hindi, CC BY 4.0) se sample stream karo.

Sangraha: 251B tokens, 22 languages; Hindi 34.5B (verified 12.6B) — IIT Madras (AI4Bharat).
Streaming se chhota subset lo (poora 12B tokens = TB scale, sandbox me nahi).

    python3 scripts/fetch_sangraha.py --rows 2000 --config verified/hin
    -> data/open-raw/sangraha_hi.txt  (ek doc per line)
"""
from __future__ import annotations

import argparse
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "open-raw", "sangraha_hi.txt")


def good(t: str) -> bool:
    """quality filter — bekar data nahi (bekar text se model kamzor hota hai)."""
    if len(t) < 100:
        return False
    dev = sum(1 for ch in t if "\u0900" <= ch <= "\u097f")
    if dev / max(1, len(t)) < 0.5:          # Devanagari Hindi
        return False
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=2000)
    ap.add_argument("--config", default="verified")
    ap.add_argument("--data-dir", default="verified/hin")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    from datasets import load_dataset
    ds = load_dataset("ai4bharat/sangraha", a.config, data_dir=a.data_dir,
                      split="train", streaming=True)
    print("dataset load ho gaya — stream shuru", flush=True)
    seen = set()
    if os.path.exists(a.out):
        seen = {l.strip()[:120] for l in open(a.out, encoding="utf-8")}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    n = chars = 0
    with open(a.out, "a", encoding="utf-8") as f:
        for r in ds:
            t = (r.get("text") or "").replace("\n", " ").strip()
            if not good(t) or t[:120] in seen:
                continue
            seen.add(t[:120])
            f.write(t + "\n")
            n += 1
            chars += len(t)
            if n >= a.rows:
                break
    print(f"sangraha: +{n} docs, {chars:,} chars -> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
