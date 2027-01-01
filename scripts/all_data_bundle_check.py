#!/usr/bin/env python3
"""all_data_bundle_check.py — bundle ki sehat: JSON, khali text, duplicate, sha1, meta."""
from __future__ import annotations
import hashlib, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
B = os.path.join(D, "ALL-DATA-BUNDLE.jsonl")
META = os.path.join(D, "all-data-bundle-meta.json")
REQ = ("src", "kind", "text", "date", "sha1")


def check() -> dict:
    problems, rows = [], []
    if not os.path.exists(B):
        return {"ok": False, "rows": 0, "problems": ["bundle file nahi hai"], "n_problems": 1}
    for i, l in enumerate(open(B, encoding="utf-8"), 1):
        if not l.strip():
            continue
        try:
            r = json.loads(l)
        except Exception as e:
            problems.append(f"line {i}: bad json ({str(e)[:40]})")
            continue
        rows.append(r)
        for k in REQ:
            if k not in r:
                problems.append(f"line {i}: '{k}' missing")
        if not (r.get("text") or "").strip():
            problems.append(f"line {i}: khali text")
        if r.get("sha1") and r["sha1"] != hashlib.sha1((r.get("text") or "").encode()).hexdigest():
            problems.append(f"line {i}: sha1 mismatch")
    texts = [r.get("text", "") for r in rows]
    if len(texts) != len(set(texts)):
        problems.append(f"duplicate text: {len(texts) - len(set(texts))}")
    shas = [r.get("sha1") for r in rows]
    if len(shas) != len(set(shas)):
        problems.append(f"duplicate sha1: {len(shas) - len(set(shas))}")
    if os.path.exists(META):
        m = json.load(open(META, encoding="utf-8"))
        if m.get("rows") != len(rows):
            problems.append(f"meta rows {m.get('rows')} != actual {len(rows)}")
    return {"ok": not problems, "rows": len(rows), "problems": problems[:20], "n_problems": len(problems)}


def main() -> int:
    r = check()
    print("bundle rows:", r["rows"], "| problems:", r["n_problems"])
    for p in r["problems"]:
        print("  -", p)
    print("BUNDLE", "OK" if r["ok"] else "PROBLEM")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
