#!/usr/bin/env python3
"""bhav_vistar.py — bhav ka vistaar: up-bhav (krodh -> chidh, rosh, jalan...) + shabd + phrases.

    python3 scripts/bhav_vistar.py --list
    python3 scripts/bhav_vistar.py krodh
    python3 scripts/bhav_vistar.py --gen      # data/vaani-vistar-sentences.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "data", "hindi-bhav-vistar.jsonl")
OUT = os.path.join(ROOT, "data", "vaani-vistar-sentences.jsonl")


def load(path: str = P) -> list[dict]:
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


def by_bhav(rows: list[dict] | None = None) -> dict:
    d = {}
    for r in rows or load():
        d.setdefault(r["bhav"], []).append(r)
    return d


def sentences(per: int = 3) -> list[dict]:
    """har upbhav se per sentences: {text, bhav, upbhav, intensity, lang}"""
    rows, seen = [], set()
    for r in load():
        w = r["words"]
        ph = r["phrases"]
        tpl = [
            "{p}।",
            "{u} — {w}।",
            "{w} की झलक है।",
            "{w} — यही {u} का भाव है।",
        ]
        for i in range(per):
            t = tpl[i % len(tpl)]
            s = t.format(p=ph[i % len(ph)], w=w[i % len(w)], u=r["upbhav"])
            if s in seen:
                continue
            seen.add(s)
            rows.append({"text": s, "bhav": r["bhav"], "upbhav": r["upbhav"],
                         "intensity": r["intensity"], "lang": "hi"})
    return rows


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("bhav", nargs="?", default=None)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--gen", action="store_true")
    ap.add_argument("--per", type=int, default=3)
    a = ap.parse_args(argv)
    if a.gen:
        rows = sentences(a.per)
        with open(OUT, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(len(rows), "sentences ->", OUT)
        return 0
    d = by_bhav()
    if a.list or not a.bhav:
        for k, v in d.items():
            print(k, "—", ", ".join(x["upbhav"] for x in v))
        return 0
    if a.bhav not in d:
        print("nahi mila:", a.bhav, "| available:", " ".join(d))
        return 1
    for r in d[a.bhav]:
        print(f"  {r['upbhav']} ({r['intensity']}) — {' '.join(r['words'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
