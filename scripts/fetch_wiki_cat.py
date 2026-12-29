#!/usr/bin/env python3
"""fetch_wiki_cat.py — Hindi Wikipedia categories se text (physics/chemistry/math).

    python3 scripts/fetch_wiki_cat.py --cat "भौतिकी" --max 60
Output: data/open-raw/wiki_cat_<slug>.txt (paragraph per line)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ("SeetalLLM-Research/1.0 (https://github.com/bhupendarsingh785/seetal-llm-2; "
      "bhupendarsingh785@gmail.com)")
API = "https://hi.wikipedia.org/w/api.php"


def api(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def cat_members(cat: str, limit: int) -> list[str]:
    out, cont = [], {}
    while len(out) < limit:
        p = {"action": "query", "list": "categorymembers", "cmtitle": "श्रेणी:" + cat,
             "cmlimit": 50, "cmnamespace": 0, "format": "json"}
        p.update(cont)
        d = api(p)
        out += [m["title"] for m in d.get("query", {}).get("categorymembers", [])]
        if "continue" not in d:
            break
        cont = d["continue"]
    return out[:limit]


def extracts(titles: list[str]) -> dict:
    """ek-ek title (explaintext full text ke liye exlimit=1 chahiye)."""
    out = {}
    for t in titles:
        p = {"action": "query", "prop": "extracts", "explaintext": 1, "exlimit": 1,
             "titles": t, "format": "json"}
        try:
            d = api(p)
            for pg in d.get("query", {}).get("pages", {}).values():
                tx = (pg.get("extract") or "").strip()
                if tx:
                    out[pg["title"]] = tx
        except Exception:
            pass
        time.sleep(0.4)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cat", default="भौतिकी")
    ap.add_argument("--max", type=int, default=60)
    a = ap.parse_args()
    titles = cat_members(a.cat, a.max)
    print("titles:", len(titles))
    ex = extracts(titles)
    lines = []
    for t, text in ex.items():
        for para in text.split("\n"):
            para = para.strip()
            if len(para) > 40:
                lines.append(f"{t}: {para}")
    os.makedirs(os.path.join(ROOT, "data", "open-raw"), exist_ok=True)
    slug = a.cat.replace(" ", "_")
    out = os.path.join(ROOT, "data", "open-raw", f"wiki_cat_{slug}.txt")
    with open(out, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("lines:", len(lines), "chars:", sum(len(l) for l in lines), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
