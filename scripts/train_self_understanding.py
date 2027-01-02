#!/usr/bin/env python3
"""train_self_understanding.py — self-understanding data ko training text + (optional) SFT.

    python3 scripts/train_self_understanding.py --dry     # sirf pairs banao
    python3 scripts/train_self_understanding.py --steps 200   # asli (torch chahiye)

Output: data/self-understanding-sft.txt  (Q/A + confidence)
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "self-understanding.jsonl")
OUT = os.path.join(ROOT, "data", "self-understanding-sft.txt")


def pairs() -> list:
    if not os.path.exists(SRC):
        return []
    out = []
    for l in open(SRC, encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        out.append(f"सवाल: {r['task']} | जवाब: {r['prediction']} | confidence: {r['confidence']} | verified: {r.get('verified_result','')}")
    return out


def write_pairs() -> int:
    p = pairs()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(p) + "\n")
    return len(p)


def train(steps: int = 200) -> int:
    """chhota SFT — agar torch + model available ho."""
    try:
        import sys
        sys.path.insert(0, ROOT)
        import torch
        from seetal_llm_2.model import ModelConfig, SEETAL2
        from seetal_llm_2.train import train as train_fn
    except Exception as e:
        print("torch/model nahi:", str(e)[:80]); return 1
    text = open(OUT, encoding="utf-8").read()
    vocab = sorted(set(text))[:2000]
    stoi = {c: i for i, c in enumerate(vocab)}
    ids = torch.tensor([stoi.get(c, 0) for c in text], dtype=torch.long)
    cfg = ModelConfig(vocab_size=max(64, len(vocab)), dim=64, layers=2, heads=4,
                      kv_heads=2, hidden=128, max_seq_len=64)
    model = SEETAL2(cfg)
    train_fn(model, ids, steps=steps, block=32, batch_size=4, lr=3e-3, log_every=max(1, steps // 2))
    os.makedirs(os.path.join(ROOT, "checkpoints"), exist_ok=True)
    torch.save(model.state_dict(), os.path.join(ROOT, "checkpoints", "self_understanding.pt"))
    print("saved checkpoints/self_understanding.pt")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--steps", type=int, default=200)
    a = ap.parse_args(argv)
    n = write_pairs()
    print("pairs:", n, "->", OUT)
    if a.dry:
        return 0
    return train(a.steps)


if __name__ == "__main__":
    raise SystemExit(main())
