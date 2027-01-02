#!/usr/bin/env python3
"""all_data_bundle.py — SAARA collected data ek bundle me (1 Jan 2027).

    python3 scripts/all_data_bundle.py

Input : data/*.jsonl (trending-*, movies-*, ai-news-*, weather-*, computer-use-*, memory-*)
        docs/VIDEO-SCRIPTS/*.md, docs/*.md (research notes)
Output: data/ALL-DATA-BUNDLE.jsonl  — har line: {"src","kind","text","date"}
        data/all-data-bundle-meta.json — counts per source
Idempotent: dobara chalane par duplicate nahi (text ka sha1).
"""
from __future__ import annotations

import glob
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
OUT = os.path.join(D, "ALL-DATA-BUNDLE.jsonl")
META = os.path.join(D, "all-data-bundle-meta.json")


def _line_for(r: dict) -> str:
    t = r.get("title") or r.get("name") or r.get("city") or ""
    if r.get("kind") == "song":
        return f"गाना: {t} | {r.get('artist_channel','')} | views {r.get('views','')} | {r.get('format','')} | {r.get('language_country','')} | {r.get('note','')}"
    if r.get("kind") == "trend":
        return f"ट्रेंड: {t} | {r.get('date','')} | {r.get('note','')}"
    if r.get("kind") in ("video", "topic"):
        return f"वीडियो: {t} | {r.get('platform','')} | {r.get('creator','')} | views {r.get('views','')} | hook {r.get('hook','')} | {r.get('script','') or r.get('starter_prompt','')} | {r.get('why','')}"
    if "industry" in r:
        return f"फिल्म: {t} | {r.get('industry','')} | {r.get('genre','')} | {r.get('year','')} | {r.get('worldwide','')} | {r.get('verdict','')} | {r.get('note','')}"
    if r.get("maker"):
        return f"AI खबर: {t} | {r.get('maker','')} | {r.get('when','')} | {r.get('detail','')} | {r.get('why','')}"
    if "tmax_c" in r or "tmin_c" in r:
        return (f"मौसम {t} {r.get('date','')}: अधिकतम {r.get('tmax_c')}°C, न्यूनतम {r.get('tmin_c')}°C, "
                f"अभी {r.get('now_c')}°C, {r.get('condition','')}, AQI {r.get('aqi')}")
    if r.get("detail") and r.get("kind") in ("model", "dataset", "benchmark", "framework", "method", "catalog", "safety", "count", "practice", "fact"):
        return f"{r.get('kind')}: {t} | {r.get('maker','')} | {r.get('detail','')}"
    return f"{r.get('kind','data')}: {t} | {json.dumps(r, ensure_ascii=False)[:400]}"


def main() -> int:
    have = set()
    rows = []
    if os.path.exists(OUT):
        for l in open(OUT, encoding="utf-8"):
            if l.strip():
                have.add(json.loads(l)["sha1"])

    def add(src: str, text: str, date: str = "2027-01-01", kind: str = "data"):
        text = (text or "").strip()
        if not text:
            return
        h = hashlib.sha1(text.encode()).hexdigest()
        if h in have:
            return
        have.add(h)
        rows.append({"src": src, "kind": kind, "text": text, "date": date, "sha1": h})

    # runtime logs training data nahi hain (2 Jan: observation-log, experience, self-predictions)
    SKIP = {"observation-log.jsonl", "experience.jsonl", "self-predictions.jsonl"}
    files = [f for f in sorted(glob.glob(os.path.join(D, "*.jsonl")))
             if os.path.basename(f) not in SKIP]
    for f in files:
        if os.path.basename(f) in ("ALL-DATA-BUNDLE.jsonl",):
            continue
        for l in open(f, encoding="utf-8"):
            if not l.strip():
                continue
            try:
                r = json.loads(l)
            except Exception:
                continue
            add(os.path.basename(f), _line_for(r), r.get("date", "2027-01-01"), r.get("kind", "data"))

    for f in sorted(glob.glob(os.path.join(ROOT, "docs", "VIDEO-SCRIPTS", "*.md"))) + \
            sorted(glob.glob(os.path.join(ROOT, "docs", "*-2027*.md"))):
        for l in open(f, encoding="utf-8"):
            l = l.strip()
            if l and not l.startswith("#") and len(l) > 25:
                add(os.path.relpath(f, ROOT), l[:400], kind="note")

    with open(OUT, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # meta
    from collections import Counter
    allrows = [json.loads(l) for l in open(OUT, encoding="utf-8") if l.strip()]
    meta = {"rows": len(allrows), "naye": len(rows),
            "by_src": dict(Counter(r["src"] for r in allrows).most_common()),
            "by_kind": dict(Counter(r["kind"] for r in allrows).most_common())}
    json.dump(meta, open(META, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("bundle rows:", meta["rows"], "| naye:", len(rows))
    print("by_src:", dict(list(meta["by_src"].items())[:8]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
