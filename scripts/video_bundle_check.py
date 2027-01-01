#!/usr/bin/env python3
"""video_bundle_check.py — video training bundle ki jaanch (1 Jan 2027).

    python3 scripts/video_bundle_check.py
Exit 1 agar bundle me kami ho.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")


def load(name):
    p = os.path.join(D, name)
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []


def main() -> int:
    fails = []
    tr = load("video-train-bundle.jsonl")
    ev = load("video-train-bundle-eval.jsonl")
    if not tr:
        fails.append("train bundle khali")
    if not ev:
        fails.append("eval bundle khali")

    for r in tr[:2000]:
        if not (r.get("prompt") and r.get("response") and r.get("kind")):
            fails.append(f"row adhoora: {str(r)[:80]}")
            break
    pairs = [(r.get("prompt"), r.get("response")) for r in tr]
    dup = sum(1 for k, n in Counter(pairs).items() if n > 1)
    if dup:
        fails.append(f"train me {dup} duplicate (prompt,response) pairs")
    inter = set(pairs) & {(r.get("prompt"), r.get("response")) for r in ev}
    if inter:
        fails.append(f"train/eval overlap: {len(inter)}")
    kinds = Counter(r.get("kind") for r in tr)
    mix = kinds.get("text", 0) / max(1, len(tr))
    if not (0.08 <= mix <= 0.16):
        fails.append(f"text mix {mix:.2%} (8-16% chahiye)")
    if kinds.get("qa", 0) < 1000:
        fails.append(f"qa pairs kam: {kinds.get('qa')}")
    meta = {}
    mp = os.path.join(D, "video-bundle-meta.json")
    if os.path.exists(mp):
        meta = json.load(open(mp, encoding="utf-8"))
    if not meta.get("videos"):
        fails.append("meta me videos nahi")
    # 1 Jan: v2 bundle bhi jaancho (agar hai)
    import os as _os
    if _os.path.exists(os.path.join(D, "video-train-bundle-v2.jsonl")):
        v2 = load("video-train-bundle-v2.jsonl")
        v2e = load("video-train-bundle-v2-eval.jsonl")
        if not v2:
            fails.append("v2 bundle khali")
        p2 = [(r.get("prompt"), r.get("response")) for r in v2]
        if len(p2) != len(set(p2)):
            fails.append("v2 me duplicate pairs")
        if set(p2) & {(r.get("prompt"), r.get("response")) for r in v2e}:
            fails.append("v2 train/eval overlap")
        m2 = {}
        mp2 = os.path.join(D, "video-bundle-v2-meta.json")
        if os.path.exists(mp2):
            m2 = json.load(open(mp2, encoding="utf-8"))
        if m2.get("missing_types"):
            fails.append(f"v2 missing types: {m2['missing_types']}")
        print("v2: train", len(v2), "eval", len(v2e), "missing_types", m2.get("missing_types"))
    for f in fails:
        print("FAIL:", f)
    print("bundle: train", len(tr), "eval", len(ev), "kinds", dict(kinds), "| text mix %.1f%%" % (mix * 100))
    print("video bundle check: OK" if not fails else f"video bundle check: {len(fails)} FAIL")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
