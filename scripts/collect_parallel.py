#!/usr/bin/env python3
"""collect_parallel.py — tez data collection: kai workers, 429 backoff, dedup.

FineWeb2 Hindi (ODF-By) rows API par parallel batches. Har worker apna offset
range leta hai; 429 (rate limit) par exponential backoff.

    python3 scripts/collect_parallel.py --workers 4 --batches 200
"""
from __future__ import annotations

import argparse
import json
import os
import random
import threading
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "open-raw", "fineweb2_hi.txt")
API = "https://datasets-server.huggingface.co/rows"
lock = threading.Lock()
stats = {"docs": 0, "chars": 0, "err": 0}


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


def worker(wid: int, start: int, batches: int, seen: set) -> None:
    off = start
    for _ in range(batches):
        delay = 2.0
        rows = None
        for attempt in range(4):
            try:
                rows = fetch(off, 100)
                break
            except Exception as e:
                stats["err"] += 1
                is429 = "429" in str(e)
                delay = delay * 2 if is429 else 1.0
                time.sleep(delay + (random.random() if is429 else 0.0))
                print("  fetch err:", str(e)[:60], flush=True)
                continue
        if rows is None:
            off += 100
            continue
        out = []
        for t in rows:
            t = (t or "").replace("\n", " ").strip()
            if good(t) and t[:120] not in seen:
                seen.add(t[:120])
                out.append(t)
        with lock:
            with open(OUT, "a", encoding="utf-8") as f:
                for t in out:
                    f.write(t + "\n")
            stats["docs"] += len(out)
            stats["chars"] += sum(map(len, out))
            if stats["docs"] % 2000 < 100:
                print(f"  {stats['docs']} docs | {stats['chars']:,} chars | err {stats['err']}", flush=True)
        off += 100


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--batches", type=int, default=200)
    ap.add_argument("--start", type=int, default=0)
    a = ap.parse_args(argv)
    seen = set()
    if os.path.exists(OUT):
        seen = {l.strip()[:120] for l in open(OUT, encoding="utf-8")}
    ths = []
    for w in range(a.workers):
        t = threading.Thread(target=worker, args=(w, a.start + w * a.batches * 100, a.batches, seen))
        t.start(); ths.append(t)
    for t in ths:
        t.join()
    print(f"parallel done: +{stats['docs']} docs, {stats['chars']:,} chars, err {stats['err']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
