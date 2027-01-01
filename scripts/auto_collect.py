#!/usr/bin/env python3
"""auto_collect.py — khud web se data laao aur bundle me daalo (1 Jan 2027).

    python3 scripts/auto_collect.py            # sab sources
    python3 scripts/auto_collect.py --list

Sources: data/collect-sources.json  [{"name","url","kind","pattern"}]
Output : data/auto-collected.jsonl  -> all_data_bundle.py ise bundle me le jaata hai
Idempotent: url+text ka sha1, dobara nahi.
Network band ho to skip (crash nahi) aur report likhta hai.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
SRC = os.path.join(D, "collect-sources.json")
OUT = os.path.join(D, "auto-collected.jsonl")
UA = {"User-Agent": "SeetalResearch/1.0 (https://github.com/bhupendarsingh785/seetal-llm-2)"}


def load_sources() -> list:
    if not os.path.exists(SRC):
        return []
    return json.load(open(SRC, encoding="utf-8"))


def fetch(url: str, timeout: int = 20) -> str:
    try:
        req = urllib.request.Request(url, headers=UA)
        return urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "ignore")
    except Exception as e:
        print("skip", url, str(e)[:60])
        return ""


def extract(html: str, pattern: str) -> list:
    """simple regex se lines nikaalo (pattern optional)."""
    if not html:
        return []
    txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", "\n", txt)
    lines = [re.sub(r"\s+", " ", l).strip() for l in txt.splitlines()]
    lines = [l for l in lines if len(l) > 30]
    if pattern:
        rx = re.compile(pattern, re.I)
        lines = [l for l in lines if rx.search(l)]
    return lines[:60]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    srcs = load_sources()
    if a.list:
        for s in srcs:
            print(s.get("name"), "|", s.get("url"))
        return 0
    have = set()
    if os.path.exists(OUT):
        for l in open(OUT, encoding="utf-8"):
            if l.strip():
                have.add(json.loads(l)["sha1"])
    added = 0
    with open(OUT, "a", encoding="utf-8") as f:
        for s in srcs:
            html = fetch(s["url"])
            for line in extract(html, s.get("pattern", "")):
                h = hashlib.sha1((s["url"] + "|" + line).encode()).hexdigest()
                if h in have:
                    continue
                have.add(h)
                f.write(json.dumps({"src": s.get("name", "web"), "url": s["url"], "kind": s.get("kind", "web"),
                                    "text": line[:400], "sha1": h, "date": "2027-01-01"}, ensure_ascii=False) + "\n")
                added += 1
    print("auto-collect added:", added)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
