#!/usr/bin/env python3
"""knowledge.py — SEETAL Knowledge & Research (Phase E): hybrid retrieval.

BM25 (lexical) + char-trigram Jaccard (fuzzy) — 0.7/0.3 blend.
Index = docs list [{"source", "text"}], JSON me save hota hai.

CLI:
  python3 knowledge.py build [--path docs]     # docs/*.md se index banao
  python3 knowledge.py search "query" [--k 5]
"""
from __future__ import annotations

import json
import math
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(ROOT, "reports", "knowledge-index.json")

TOKEN_RE = re.compile(r"[A-Za-z0-9\u0900-\u097f]+")


def tokenize(text: str):
    return [t.lower() for t in TOKEN_RE.findall(text)]


def trigrams(text: str):
    s = re.sub(r"\s+", " ", text.lower())
    return {s[i:i + 3] for i in range(max(0, len(s) - 2))}


class KnowledgeIndex:
    def __init__(self, docs=None):
        self.docs = docs or []
        self._build()

    def _build(self):
        self.df = Counter()
        self.tf = []
        self.dl = []
        for d in self.docs:
            toks = tokenize(d.get("text", ""))
            c = Counter(toks)
            self.tf.append(c)
            self.dl.append(len(toks))
            self.df.update(c.keys())
        self.N = len(self.docs)
        self.avgdl = (sum(self.dl) / self.N) if self.N else 0.0
        self._tri = [trigrams(d.get("text", "")[:4000]) for d in self.docs]

    def bm25(self, query: str, k1: float = 1.5, b: float = 0.75):
        qs = tokenize(query)
        scores = []
        for i, c in enumerate(self.tf):
            s = 0.0
            for t in qs:
                if t not in c:
                    continue
                idf = math.log(1 + (self.N - self.df[t] + 0.5) / (self.df[t] + 0.5))
                f = c[t]
                dl = self.dl[i]
                s += idf * (f * (k1 + 1)) / (f + k1 * (1 - b + b * dl / (self.avgdl or 1)))
            scores.append(s)
        return scores

    def search(self, query: str, k: int = 5):
        """Hybrid: 0.7 * BM25(normalised) + 0.3 * trigram Jaccard."""
        if not self.docs:
            return []
        bm = self.bm25(query)
        mx = max(bm) or 1.0
        q3 = trigrams(query)
        out = []
        for i, d in enumerate(self.docs):
            d3 = self._tri[i]
            tri = (len(q3 & d3) / len(q3 | d3)) if (q3 and d3) else 0.0
            score = 0.7 * (bm[i] / mx) + 0.3 * tri
            if score > 0:
                out.append({"score": round(score, 4), "source": d.get("source", ""),
                            "text": d.get("text", "")[:300]})
        out.sort(key=lambda r: (-r["score"], r["source"]))
        return out[:k]

    def save(self, path: str = INDEX):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump({"docs": self.docs}, open(path, "w", encoding="utf-8"), ensure_ascii=False)

    @classmethod
    def load(cls, path: str = INDEX):
        if not os.path.exists(path):
            return cls([])
        return cls(json.load(open(path, encoding="utf-8")).get("docs", []))


def build_from_dir(path: str) -> KnowledgeIndex:
    docs = []
    for f in sorted(os.listdir(path)):
        if f.endswith((".md", ".txt")):
            p = os.path.join(path, f)
            docs.append({"source": f"{os.path.basename(path)}/{f}",
                         "text": open(p, encoding="utf-8", errors="ignore").read()})
    return KnowledgeIndex(docs)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="SEETAL knowledge retrieval")
    sub = ap.add_subparsers(dest="cmd")
    b = sub.add_parser("build")
    b.add_argument("--path", default=os.path.join(ROOT, "docs"))
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--k", type=int, default=5)
    a = ap.parse_args(argv)

    if a.cmd == "build":
        idx = build_from_dir(a.path)
        idx.save()
        print(f"index built: {len(idx.docs)} docs -> {INDEX}")
        return 0
    if a.cmd == "search":
        idx = KnowledgeIndex.load()
        for r in idx.search(a.query, a.k):
            print(f"{r['score']:.3f}  {r['source']}  {r['text'][:120].replace(chr(10),' ')}")
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
