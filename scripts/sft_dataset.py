#!/usr/bin/env python3
"""sft_dataset.py — masked SFT dataset: sirf response par loss (prompt par -100).

    python3 scripts/sft_dataset.py [--block 256] [--out data/sft-masked.npz]

Kyun: purana SFT random 256-token chunks par tha -> prompt+response dono par loss,
model "udaas" par collapse (sft_accuracy 0.10). Ab pair-wise, response-only loss.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.tokenizer import BPE  # noqa: E402

PREFIX = "प्रश्न: "
MID = "\nउत्तर: "


def build(block: int = 256) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    tok = BPE.load(os.path.join(ROOT, "checkpoints", "tokenizer.json"))
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "data", "hindi-sft.jsonl"),
                                         encoding="utf-8") if l.strip()]
    X, Y, split = [], [], []
    trunc = 0
    for r in rows:
        p = PREFIX + r["prompt"] + MID
        t = p + r["response"] + "\n"
        ids = tok.encode(t)
        np_ = len(tok.encode(p))
        if len(ids) > block + 1:
            ids = ids[: block + 1]
            trunc += 1
        x = ids[:-1]
        y = list(ids[1:])
        # prompt positions: loss nahi (y[i] = token i+1; prompt ke tokens par -100)
        for i in range(min(np_ - 1, len(y))):
            y[i] = -100
        x = x + [0] * (block - len(x))
        y = y + [-100] * (block - len(y))
        X.append(x[:block]); Y.append(y[:block])
        h = int(hashlib.sha1(str(r["prompt"]).encode()).hexdigest()[:8], 16)
        split.append("val" if h % 10 == 0 else "train")
    Xa = np.array(X, dtype=np.int32); Ya = np.array(Y, dtype=np.int32)
    sa = np.array([1 if s == "val" else 0 for s in split], dtype=np.int8)
    print(f"sft pairs: {len(rows)} | block {block} | truncated {trunc} | val {int(sa.sum())} | train {int((1-sa).sum())}")
    print(f"loss tokens per sample (avg): {(Ya != -100).sum(1).mean():.1f}")
    return Xa, Ya, sa


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--block", type=int, default=256)
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "sft-masked.npz"))
    a = ap.parse_args(argv)
    X, Y, s = build(a.block)
    np.savez_compressed(a.out, X=X, Y=Y, val=s)
    print("saved:", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
