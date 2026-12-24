#!/usr/bin/env python3
"""train_v3.py — SEETAL-LLM v3 (uncapped) ko open corpus par train karo.

    python3 scripts/train_v3.py --steps 200
    python3 scripts/train_v3.py --steps 3000 --d-model 128 --layers 4

Data: data/corpus-open.txt + data/corpus-open-val.txt
Tokenizer: seetal_llm_2.tokenizer (shared — duplicate nahi).
"""
from __future__ import annotations

import argparse
import os
import sys

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.tokenizer import BPE, encode_chunks       # noqa: E402
from seetal_llm_v3 import SeetalConfig, SeetalLLM           # noqa: E402
from seetal_llm_v3.train import TrainConfig, train_loop     # noqa: E402


def make_get_batch(tr, va, block, batch, gen):
    def get_batch(split):
        data = tr if split == "train" else va
        ix = torch.randint(0, len(data) - block - 1, (batch,), generator=gen)
        x = torch.stack([data[i:i + block] for i in ix])
        y = torch.stack([data[i + 1:i + block + 1] for i in ix])
        return x, y
    return get_batch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "corpus-open.txt"))
    ap.add_argument("--val", default=os.path.join(ROOT, "data", "corpus-open-val.txt"))
    ap.add_argument("--steps", type=int, default=200)
    ap.add_argument("--block", type=int, default=64)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--d-model", type=int, default=128)
    ap.add_argument("--heads", type=int, default=4)
    ap.add_argument("--kv-heads", type=int, default=2)
    ap.add_argument("--layers", type=int, default=4)
    ap.add_argument("--hidden", type=int, default=256)
    ap.add_argument("--vocab", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default=os.path.join(ROOT, "checkpoints-v3"))
    ap.add_argument("--qk-norm", action="store_true")
    ap.add_argument("--schedule", choices=["wsd", "cosine"], default="wsd")
    ap.add_argument("--weight-decay", type=float, default=0.1)
    ap.add_argument("--beta2", type=float, default=0.95)
    ap.add_argument("--init-std", type=float, default=0.02,
                    help="<=0 -> PyTorch default init (v2 jaisa)")
    ap.add_argument("--moe", action="store_true")
    ap.add_argument("--experts", type=int, default=4)
    ap.add_argument("--top-k", type=int, default=2)
    ap.add_argument("--sliding", type=int, default=0, help="sliding window (0 = off)")
    ap.add_argument("--mtp", type=int, default=0, help="MTP heads (0 = off)")
    a = ap.parse_args()

    torch.manual_seed(a.seed)
    text = open(a.data, encoding="utf-8").read()
    vtext = open(a.val, encoding="utf-8").read()
    tokp = os.path.join(ROOT, "checkpoints", "tokenizer.json")
    tok = BPE.load(tokp) if os.path.exists(tokp) else BPE.train(text, vocab_size=a.vocab)
    tr = torch.tensor(encode_chunks(tok, text), dtype=torch.long)
    va = torch.tensor(encode_chunks(tok, vtext), dtype=torch.long)
    print(f"train {len(tr):,} tok | val {len(va):,} tok | vocab {tok.vocab_size}")

    cfg = SeetalConfig(vocab_size=tok.vocab_size, dim=a.d_model, layers=a.layers,
                       heads=a.heads, kv_heads=a.kv_heads, hidden=a.hidden,
                       max_seq_len=max(a.block, 64), qk_norm=a.qk_norm, init_std=a.init_std,
                       mlp_type="moe" if a.moe else "swiglu",
                       num_experts=a.experts, top_k_experts=a.top_k,
                       sliding_window=a.sliding or None, mtp_tokens=a.mtp)
    model = SeetalLLM(cfg)
    print("params:", model.count_parameters())

    gen = torch.Generator().manual_seed(a.seed)
    gb = make_get_batch(tr, va, a.block, a.batch, gen)
    tcfg = TrainConfig(max_steps=a.steps, batch_size=a.batch, seq_len=a.block,
                       lr=a.lr, schedule=a.schedule, weight_decay=a.weight_decay,
                       beta2=a.beta2, out_dir=a.out, seed=a.seed,
                       eval_every=max(1, a.steps // 5),
                       save_every=max(1, a.steps // 2))
    summary = train_loop(model, tcfg, gb)
    print("final:", summary["final"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
