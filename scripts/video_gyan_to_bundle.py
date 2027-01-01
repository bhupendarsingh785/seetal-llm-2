#!/usr/bin/env python3
"""video_gyan_to_bundle.py — video/song/movie ka research data -> text training bundle.

    python3 scripts/video_gyan_to_bundle.py

data/trending-*.jsonl, data/movies-2026-2027.jsonl, docs/VIDEO-SCRIPTS/*.md se
Hindi Q&A lines banata hai aur kaggle/data-dataset/train-bundle.txt me jodta hai.
(video file nahi — sirf details/script ka gyan, jo model padh kar seekhta hai)
"""
from __future__ import annotations

import glob
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
BUNDLE = os.path.join(ROOT, "kaggle", "data-dataset", "train-bundle.txt")


def lines_from_jsonl():
    out = []
    for p in sorted(glob.glob(os.path.join(D, "trending-*.jsonl"))) + [os.path.join(D, "movies-2026-2027.jsonl"),
                                                                       os.path.join(D, "ai-news-2027-01-01.jsonl")]:
        if not os.path.exists(p):
            continue
        for l in open(p, encoding="utf-8"):
            if not l.strip():
                continue
            r = json.loads(l)
            t = r.get("title") or r.get("name") or ""
            if r.get("kind") == "song":
                out.append(f"गाना: {t} | कलाकार: {r.get('artist_channel','')} | views: {r.get('views','')} | "
                           f"format: {r.get('format','')} | भाषा: {r.get('language_country','')} | {r.get('note','')}")
            elif r.get("kind") == "trend":
                out.append(f"ट्रेंड: {t} | date: {r.get('date','')} | {r.get('note','')}")
            elif r.get("kind") in ("video", "topic"):
                out.append(f"वीडियो: {t} | platform: {r.get('platform','')} | creator: {r.get('creator','')} | "
                           f"views: {r.get('views','')} | hook: {r.get('hook','')} | script: {r.get('script','') or r.get('starter_prompt','')} | "
                           f"क्यों: {r.get('why','')}")
            elif r.get("maker"):
                out.append(f"AI खबर: {t} | {r.get('maker','')} | {r.get('when','')} | {r.get('detail','')} | {r.get('why','')}")
            elif "industry" in r:
                out.append(f"फिल्म: {t} | {r.get('industry','')} | genre: {r.get('genre','')} | {r.get('year','')} | "
                           f"worldwide: {r.get('worldwide','')} | {r.get('verdict','')} | {r.get('note','')}")
    return out


def main() -> int:
    lines = [l.strip() for l in lines_from_jsonl() if l.strip()]
    for f in sorted(glob.glob(os.path.join(ROOT, "docs", "VIDEO-SCRIPTS", "*.md"))):
        for l in open(f, encoding="utf-8"):
            l = l.strip()
            if l and not l.startswith("#") and len(l) > 25:
                lines.append(l[:300])
    have = set()
    old = open(BUNDLE, encoding="utf-8").read().splitlines()
    for l in old:
        have.add(hashlib.sha1(l.strip().encode()).hexdigest())
    add = []
    for l in lines:
        h = hashlib.sha1(l.encode()).hexdigest()
        if h not in have:
            have.add(h); add.append(l)
    with open(BUNDLE, "a", encoding="utf-8") as f:
        for l in add:
            f.write(l + "\n")
    print("bundle:", len(old), "->", len(old) + len(add), "| naye:", len(add))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
