#!/usr/bin/env python3
"""bundle_to_train_text.py — ALL-DATA-BUNDLE ke text ko train-bundle.txt me daalo.

Trainer sirf kaggle/data-dataset/train-bundle.txt padhta hai (seetal_train_gpu.py),
isliye bundle ki lines wahan add karni padti hain. Dedupe: exact line.
"""
from __future__ import annotations
import gzip, hashlib, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "data", "ALL-DATA-BUNDLE.jsonl.gz")
T = os.path.join(ROOT, "kaggle", "data-dataset", "train-bundle.txt")


def main() -> int:
    if not os.path.exists(B):
        print("bundle nahi hai"); return 1
    have = {hashlib.sha1(l.strip().encode()).hexdigest() for l in open(T, encoding="utf-8") if l.strip()}
    add = []
    with gzip.open(B, "rt", encoding="utf-8") as f:
        for l in f:
            if not l.strip():
                continue
            t = (json.loads(l).get("text") or "").strip()
            if not t:
                continue
            h = hashlib.sha1(t.encode()).hexdigest()
            if h in have:
                continue
            have.add(h); add.append(t)
    if add:
        with open(T, "a", encoding="utf-8") as f:
            for t in add:
                f.write(t + "\n")
    print("train-bundle me jode:", len(add))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
