#!/usr/bin/env python3
"""fetch_wiki.py — Hindi Wikipedia se open text laao (CC BY-SA 4.0).

    python3 scripts/fetch_wiki.py --requests 200

Wikimedia API: random articles, `exintro=1` (20 intros per request).
User-Agent ZAROORI hai (warna "too many requests"). 1s gap — rate limit.
Output: data/open-raw/wiki_hi.txt (ek paragraph per line).
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "open-raw", "wiki_hi.txt")

UA = ("SeetalLLM-Research/1.0 "
      "(https://github.com/bhupendarsingh785/seetal-llm-2; bhupendarsingh785@gmail.com)")
API = ("https://hi.wikipedia.org/w/api.php?action=query&generator=random"
       "&grnnamespace=0&grnlimit=20&prop=extracts&explaintext=1&exintro=1"
       "&exlimit=max&format=json")


def good(t: str) -> bool:
    """Bekar data nahi — quality filter (Arjun: 'bekar data nahin lena hai').

    - 200 char se chhota = stub -> nahi
    - Devanagari ratio 0.5 se kam -> Hindi text nahi
    - list/table jaisa (bahut numbers/commas) -> nahi
    """
    if len(t) < 200:
        return False
    dev = sum(1 for ch in t if "\u0900" <= ch <= "\u097f")
    if dev / max(1, len(t)) < 0.5:
        return False
    digits = sum(1 for ch in t if ch.isdigit())
    if digits / len(t) > 0.15:
        return False
    if t.count(",") / len(t) > 0.05:
        return False
    return True


def fetch_once():
    req = urllib.request.Request(API, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", type=int, default=200)
    ap.add_argument("--sleep", type=float, default=1.0)
    a = ap.parse_args()

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    seen = set()
    if os.path.exists(OUT):
        for ln in open(OUT, encoding="utf-8"):
            seen.add(ln.strip()[:80])

    lines = []
    n_ok = 0
    for i in range(a.requests):
        try:
            d = fetch_once()
            pages = d.get("query", {}).get("pages", {})
            got = 0
            for p in pages.values():
                t = (p.get("extract") or "").strip().replace("\n", " ")
                if not good(t):
                    continue
                k = t[:80]
                if k in seen:
                    continue
                seen.add(k)
                lines.append(t)
                got += 1
            n_ok += got
        except Exception as e:
            print(f"  req {i}: {type(e).__name__}: {e}", flush=True)
            time.sleep(5)
            continue
        if (i + 1) % 20 == 0:
            print(f"  {i+1}/{a.requests} requests | {n_ok} paragraphs | {sum(map(len, lines)):,} chars",
                  flush=True)
        time.sleep(a.sleep)

    with open(OUT, "a", encoding="utf-8") as fh:
        for ln in lines:
            fh.write(ln + "\n")
    print(f"done: +{n_ok} paragraphs | file {os.path.getsize(OUT):,} B")
    return 0


if __name__ == "__main__":
    sys.exit(main())
