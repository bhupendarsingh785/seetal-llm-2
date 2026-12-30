#!/usr/bin/env python3
"""av_collect_commons.py — Wikimedia Commons se open-license video collect karo.

    python3 scripts/av_collect_commons.py --queries "pendulum physics,falling ball,walking" --max 8
Manifest me add (kind=video, source=wikimedia commons, licence extmetadata se).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AV = os.path.join(ROOT, "data", "audio-video")
MANIFEST = os.path.join(AV, "manifest.jsonl")
OUT = os.path.join(ROOT, "data", "open-raw", "video-commons")
UA = ("SeetalLLM-Research/1.0 (https://github.com/bhupendarsingh785/seetal-llm-2; "
      "bhupendarsingh785@gmail.com)")
API = "https://commons.wikimedia.org/w/api.php"


def api(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.loads(r.read().decode("utf-8"))
            if "query" in d:
                return d
            last = d
        except Exception as e:
            last = e
        time.sleep(2)
    return last if isinstance(last, dict) else {}


def search(q: str, limit: int = 10) -> list[dict]:
    """list=search se titles, phir imageinfo (mime/size/licence)."""
    d = api({"action": "query", "list": "search", "srsearch": q + " filetype:video",
             "srnamespace": "6", "srlimit": str(limit), "format": "json"})
    titles = [r["title"] for r in d.get("query", {}).get("search", [])]
    if not titles:
        return []
    d2 = api({"action": "query", "titles": "|".join(titles), "prop": "imageinfo",
              "iiprop": "url|size|extmetadata|mime", "format": "json"})
    out = []
    for pg in d2.get("query", {}).get("pages", {}).values():
        ii = (pg.get("imageinfo") or [{}])[0]
        if not str(ii.get("mime", "")).startswith("video"):
            continue
        out.append({"title": pg["title"], "url": ii.get("url"), "size": ii.get("size", 0),
                    "license": (ii.get("extmetadata", {}).get("LicenseShortName", {}) or {}).get("value", "?")})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", default="pendulum physics,falling ball,walking person")
    ap.add_argument("--max", type=int, default=6)
    ap.add_argument("--max-mb", type=float, default=25.0)
    a = ap.parse_args(argv)
    os.makedirs(OUT, exist_ok=True)
    have = set()
    if os.path.exists(MANIFEST):
        for l in open(MANIFEST, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); have.add(r.get("sha256_16", ""))
    rows = []
    for q in [x.strip() for x in a.queries.split(",") if x.strip()]:
        for r in search(q, 8):
            if len(rows) >= a.max:
                break
            if not r["url"] or r["size"] > a.max_mb * 1e6:
                continue
            fn = os.path.join(OUT, r["title"].replace("File:", "").replace(" ", "_"))
            try:
                req = urllib.request.Request(r["url"], headers={"User-Agent": UA})
                data = urllib.request.urlopen(req, timeout=60).read()
            except Exception as e:
                print("skip", r["title"], str(e)[:60]); continue
            h = hashlib.sha256(data).hexdigest()[:16]
            if h in have:
                continue
            open(fn, "wb").write(data)
            have.add(h)
            rows.append({"kind": "video", "path": fn, "name": r["title"],
                         "source": "wikimedia commons", "licence": r["license"],
                         "sha256_16": h, "duration_s": None, "date": date.today().isoformat()})
            print("added", r["title"], round(len(data) / 1e6, 1), "MB", r["license"])
            time.sleep(0.5)
    with open(MANIFEST, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("total added:", len(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
