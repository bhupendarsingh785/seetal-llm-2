#!/usr/bin/env python3
"""collect_more.py — ek AI ko jo data chahiye (multi-source, quality-filtered).

Sources (sab allowlisted, open):
  simple-en : simple.wikipedia.org  (CC BY-SA) — aasan English gyaan
  en-wiki   : en.wikipedia.org      (CC BY-SA) — English general knowledge
  arxiv     : export.arxiv.org      — nayi research ke abstracts (cs.CL, cs.AI, cs.LG, math, physics)

Output: data-collected/<file>.txt — ek paragraph per line
Dedupe: pehle 80 chars se. Bekar data nahi (quality filter).
"""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "data-collected")
UA = ("SeetalLLM-Research/1.0 "
      "(https://github.com/bhupendarsingh785/seetal-llm-2; bhupendarsingh785@gmail.com)")
ARXIV_CATS = ["cs.CL", "cs.AI", "cs.LG", "math.PR", "physics.gen-ph"]


def _get(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def good_en(t: str) -> bool:
    """English text quality filter — bekar data nahi."""
    if len(t) < 200:
        return False
    letters = sum(1 for c in t if c.isalpha())
    if letters / len(t) < 0.55:
        return False
    if any(c.isdigit() for c in t) and sum(c.isdigit() for c in t) / len(t) > 0.15:
        return False
    if t.count(",") / len(t) > 0.06:
        return False
    low = t.lower()
    for bad in ("may refer to", "disambiguation", "this article is a stub"):
        if bad in low:
            return False
    return True


def wiki_random(lang: str, requests: int, sleep: float = 1.0):
    api = (f"https://{lang}.wikipedia.org/w/api.php?action=query&generator=random"
           "&grnnamespace=0&grnlimit=20&prop=extracts&explaintext=1&exintro=1"
           "&exlimit=max&format=json")
    for _ in range(requests):
        try:
            d = json.loads(_get(api).decode("utf-8"))
        except Exception as e:
            print("wiki error:", e)
            time.sleep(3)
            continue
        pages = d.get("query", {}).get("pages", {})
        for p in pages.values():
            t = " ".join((p.get("extract") or "").split())
            if t:
                yield t
        time.sleep(sleep)


def arxiv(max_results: int, sleep: float = 3.0):
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for cat in ARXIV_CATS:
        url = ("https://export.arxiv.org/api/query?search_query=cat:%s"
               "&start=0&max_results=%d&sortBy=submittedDate&sortOrder=descending"
               % (cat, max_results))
        try:
            root = ET.fromstring(_get(url).decode("utf-8", "replace"))
        except Exception as e:
            print("arxiv error:", cat, e)
            time.sleep(5)
            continue
        for e in root.findall("a:entry", ns):
            ti = e.find("a:title", ns)
            su = e.find("a:summary", ns)
            title = " ".join((ti.text or "").split()) if ti is not None else ""
            summ = " ".join((su.text or "").split()) if su is not None else ""
            if title and summ:
                yield f"{title}: {summ}"
        time.sleep(sleep)


SOURCES = {
    "simple-en": ("simple-en.txt", lambda n: wiki_random("simple", n)),
    "en-wiki": ("wiki-en.txt", lambda n: wiki_random("en", n)),
    "arxiv": ("arxiv.txt", lambda n: arxiv(n)),
}


def append_new(out_path: str, texts, good) -> int:
    os.makedirs(OUTDIR, exist_ok=True)
    have = set()
    if os.path.exists(out_path):
        have = {l.strip()[:80] for l in open(out_path, encoding="utf-8") if l.strip()}
    new = []
    for t in texts:
        t = " ".join(t.split())
        if good(t) and t[:80] not in have:
            have.add(t[:80])
            new.append(t)
    if new:
        with open(out_path, "a", encoding="utf-8") as fh:
            for t in new:
                fh.write(t + "\n")
    return len(new)


def run_source(name: str, requests: int) -> int:
    fname, gen = SOURCES[name]
    out = os.path.join(OUTDIR, fname)
    n = append_new(out, gen(requests), good_en)
    size = os.path.getsize(out) if os.path.exists(out) else 0
    print(f"collect_more: {name} +{n} | {fname} {size:,} B")
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="all",
                    choices=list(SOURCES) + ["all"])
    ap.add_argument("--requests", type=int, default=5)
    a = ap.parse_args()
    names = list(SOURCES) if a.source == "all" else [a.source]
    for nm in names:
        run_source(nm, a.requests)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
