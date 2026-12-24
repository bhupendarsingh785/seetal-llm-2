#!/usr/bin/env python3
"""ablate.py — QK-Norm / WSD / EMA ka asli asar naapo.

    python3 scripts/ablate.py --steps 800

Same seed, same data, same steps — sirf ek cheez badalti hai.
Report: reports/ablation.json
"""
from __future__ import annotations

import json
import os
import sys
import time

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.model import SEETAL2, ModelConfig   # noqa: E402
from seetal_llm_2.tokenizer import BPE, encode_chunks  # noqa: E402
from seetal_llm_2.train import train, val_loss        # noqa: E402


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=800)
    ap.add_argument("--dim", type=int, default=128)
    ap.add_argument("--layers", type=int, default=4)
    ap.add_argument("--heads", type=int, default=4)
    ap.add_argument("--kv-heads", type=int, default=2)
    ap.add_argument("--hidden", type=int, default=256)
    ap.add_argument("--block", type=int, default=64)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()

    tok = BPE.load(os.path.join(ROOT, "checkpoints", "tokenizer.json"))
    text = open(os.path.join(ROOT, "data", "corpus-open.txt"), encoding="utf-8").read()
    vtext = open(os.path.join(ROOT, "data", "corpus-open-val.txt"), encoding="utf-8").read()
    ids = torch.tensor(encode_chunks(tok, text), dtype=torch.long)
    vids = torch.tensor(encode_chunks(tok, vtext), dtype=torch.long)

    variants = [
        ("baseline", dict(qk_norm=False), "cosine", 0),
        ("qk_norm", dict(qk_norm=True), "cosine", 0),
        ("wsd", dict(qk_norm=False), "wsd", 0),
        ("ema", dict(qk_norm=False), "cosine", 100),
        ("qk_norm+wsd", dict(qk_norm=True), "wsd", 0),
    ]
    out = []
    for name, extra, sched, ema_last in variants:
        torch.manual_seed(a.seed)
        cfg = ModelConfig(vocab_size=tok.vocab_size, dim=a.dim, layers=a.layers,
                          heads=a.heads, kv_heads=a.kv_heads, hidden=a.hidden,
                          max_seq_len=a.block, **extra)
        m = SEETAL2(cfg)
        v0, _ = val_loss(m, vids, a.block, a.batch)
        t0 = time.time()
        train(m, ids, steps=a.steps, block=a.block, batch_size=a.batch,
              lr=a.lr, seed=a.seed, log_every=10**9, schedule=sched,
              ema_last=ema_last)
        v1, p1 = val_loss(m, vids, a.block, a.batch)
        rec = {"name": name, "val_loss": round(v1, 4), "val_ppl": round(p1, 2),
               "params": int(m.n_params()), "seconds": round(time.time() - t0, 1)}
        out.append(rec)
        print(f"  {name:14s} val {v1:.4f}  ppl {p1:6.2f}  ({rec['seconds']}s)", flush=True)

    base = out[0]["val_loss"]
    for r in out:
        r["delta_vs_baseline"] = round(r["val_loss"] - base, 4)
    print(f"\nbaseline val {base:.4f}")
    for r in out[1:]:
        print(f"  {r['name']:14s} {r['delta_vs_baseline']:+.4f}")

    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "ablation.json"), "w", encoding="utf-8") as fh:
        json.dump({"steps": a.steps, "seed": a.seed, "variants": out}, fh, indent=1)
    print("report: reports/ablation.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
