#!/usr/bin/env python3
"""rag_onehop.py — retrieval + generation EK hi hop me (moss jaisa, 1 Jan 2027).

    python3 scripts/rag_onehop.py "hook kaise banta hai" [--bank main] [--k 3]

retrieval: data/memory-bank/{bank}.jsonl + data/*.txt se token overlap
generation: retrieved context se grounded jawab (rule-based; model hook pluggable)
"""
from __future__ import annotations

import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def _tok(s: str) -> set:
    return {w for w in re.findall(r"[\w\u0900-\u097F]+", (s or "").lower()) if len(w) > 2}


def retrieve(query: str, bank: str = "main", k: int = 3, extra_files: list | None = None) -> list:
    import memory_mcp as mm
    hits = [h["text"] for h in mm.search(bank, query, k=k)]
    files = extra_files or [os.path.join(ROOT, "data", "hindi-gyan.txt")]
    qs = _tok(query)
    for f in files:
        if not os.path.exists(f):
            continue
        try:
            for line in open(f, encoding="utf-8"):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                ts = _tok(line)
                sc = len(qs & ts) / max(1, len(qs))
                if sc >= 0.4:
                    hits.append(line[:300])
        except OSError:
            continue
    # dedupe, order rakho
    seen, out = set(), []
    for h in hits:
        if h not in seen:
            seen.add(h); out.append(h)
    return out[:k]


def _overlap(q: str, c: str) -> float:
    qs, cs = _tok(q), _tok(c)
    return len(qs & cs) / max(1, len(qs))


def generate(query: str, ctx: list) -> str:
    """Grounded answer — best line pehle, phir baaki context (1 Jan upgrade).

    Research: retrieval me "similarity" se zyada "informativeness" matter karti hai
    (RAG survey). Isliye best line ko sabse pehle rakhte hain + confidence.
    """
    if not ctx:
        return "इस सवाल का जवाब मेरे पास नहीं है — डेटा में नहीं मिला।"
    ranked = sorted(ctx, key=lambda c: -_overlap(query, c))
    best = ranked[0]
    conf = round(_overlap(query, best), 2)
    rest = " ".join(f"({i+2}) {c}" for i, c in enumerate(ranked[1:]))
    tail = f" {rest}" if rest else ""
    return f"सवाल: {query}\nजवाब: {best}{tail}\n(confidence {conf}, {len(ctx)} source)"


def ask(query: str, bank: str = "main", k: int = 3, extra_files: list | None = None) -> dict:
    ctx = retrieve(query, bank=bank, k=k, extra_files=extra_files)
    return {"query": query, "context": ctx, "answer": generate(query, ctx), "hops": 1}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--bank", default="main")
    ap.add_argument("--k", type=int, default=3)
    a = ap.parse_args(argv)
    r = ask(a.query, bank=a.bank, k=a.k)
    print(r["answer"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
