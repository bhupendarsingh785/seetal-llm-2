#!/usr/bin/env python3
"""bench_suite.py — apna eval set (benchmark) 1 Jan 2027.

data/bench-qa.jsonl: {"q":..., "expect_keywords":[...]}
    python3 scripts/bench_suite.py                 # built-in set par chalao
    python3 scripts/bench_suite.py --answer-fn ...  # apna model hook

Score: exact keyword match (kitne expect keywords jawab me aaye).
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
QA = os.path.join(D, "bench-qa.jsonl")

BUILTIN = [
    {"q": "hook kaise banta hai?", "expect_keywords": ["hook", "second"]},
    {"q": "scaling law kya kehta hai?", "expect_keywords": ["params", "tokens"]},
    {"q": "GQA kya karta hai?", "expect_keywords": ["KV", "cache"]},
    {"q": "3DGS kya hai?", "expect_keywords": ["splat", "3D"]},
    {"q": "TTS me bhav kaise aata hai?", "expect_keywords": ["bhav", "awaaz"]},
]


def load_set() -> list:
    if os.path.exists(QA):
        rows = [json.loads(l) for l in open(QA, encoding="utf-8") if l.strip()]
        if rows:
            return rows
    return BUILTIN


def score(answer: str, expect: list) -> float:
    a = (answer or "").lower()
    if not expect:
        return 0.0
    hit = sum(1 for k in expect if str(k).lower() in a)
    return round(hit / len(expect), 3)


def run(answer_fn, rows: list | None = None) -> dict:
    rows = rows or load_set()
    res = []
    for r in rows:
        a = answer_fn(r["q"])
        res.append({"q": r["q"], "answer": a, "score": score(a, r.get("expect_keywords", []))})
    avg = sum(x["score"] for x in res) / max(1, len(res))
    return {"n": len(res), "avg": round(avg, 3), "results": res}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    import sys
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import rag_onehop
    out = run(lambda q: rag_onehop.ask(q, bank="main", k=2)["answer"])
    print("bench n:", out["n"], "avg:", out["avg"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
