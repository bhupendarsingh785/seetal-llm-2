#!/usr/bin/env python3
"""fetch_fineweb2.py — FineWeb2 Hindi (ODC-By 1.0) se text laao (HF datasets-server API).

FineWeb2 hin_Deva: 22,095,985 rows (HuggingFaceFW/fineweb-2, Common Crawl se cleaned).
Sandbox me streaming/parquet fail hua, par datasets-server /rows API chalti hai.

    python3 scripts/fetch_fineweb2.py --rows 2000
    -> data/open-raw/fineweb2_hi.txt  (ek doc per line)
"""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "open-raw", "fineweb2_hi.txt")
API = "https://datasets-server.huggingface.co/rows"


def good(t: str) -> bool:
    if len(t) < 100:
        return False
    dev = sum(1 for ch in t if "\u0900" <= ch <= "\u097f")
    return dev / max(1, len(t)) >= 0.5


def fetch(offset: int, length: int = 100) -> list:
    q = urllib.parse.urlencode({"dataset": "HuggingFaceFW/fineweb-2", "config": "hin_Deva",
                                "split": "train", "offset": offset, "length": length})
    with urllib.request.urlopen(f"{API}?{q}", timeout=60) as r:
        d = json.loads(r.read())
    return [x["row"].get("text", "") for x in d.get("rows", [])]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=2000)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    seen = set()
    if os.path.exists(a.out):
        seen = {l.strip()[:120] for l in open(a.out, encoding="utf-8")}
    n = chars = 0
    off = a.start
    with open(a.out, "a", encoding="utf-8") as f:
        while n < a.rows:
            try:
                rows = fetch(off, 100)
            except Exception as e:
                print("  fetch err:", str(e)[:100], flush=True)
                time.sleep(3)
                continue
            if not rows:
                break
            for t in rows:
                t = (t or "").replace("\n", " ").strip()
                if not good(t) or t[:120] in seen:
                    continue
                seen.add(t[:120])
                f.write(t + "\n")
                n += 1
                chars += len(t)
                if n >= a.rows:
                    break
            off += 100
            if n % 500 < 100:
                print(f"  {n} docs, {chars:,} chars", flush=True)
    print(f"fineweb2: +{n} docs, {chars:,} chars -> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
