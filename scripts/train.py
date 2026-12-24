#!/usr/bin/env python3
"""train.py — SEETAL-LLM-2 ko open corpus par train karo.

    python3 scripts/train.py --steps 2000
    python3 scripts/train.py --steps 300 --d-model 64 --layers 2   # smoke

Data: data/corpus-open.txt (train) + data/corpus-open-val.txt (val)
  — `scripts/build_corpus.py` se banta hai (HuggingFace open datasets).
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
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "corpus-open.txt"))
    ap.add_argument("--val", default=os.path.join(ROOT, "data", "corpus-open-val.txt"))
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--block", type=int, default=64)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--d-model", type=int, default=128)
    ap.add_argument("--heads", type=int, default=4)
    ap.add_argument("--kv-heads", type=int, default=2)
    ap.add_argument("--layers", type=int, default=4)
    ap.add_argument("--hidden", type=int, default=256)
    ap.add_argument("--vocab", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default=os.path.join(ROOT, "checkpoints"))
    ap.add_argument("--compile", action="store_true", help="torch.compile (dheema compile, tez run)")
    ap.add_argument("--schedule", choices=["cosine", "wsd"], default="wsd",
                    help="lr schedule (ablation: wsd -0.21 val loss vs cosine)")
    ap.add_argument("--qk-norm", action="store_true", help="QK-Norm (ablation: neutral)")
    a = ap.parse_args()

    torch.manual_seed(a.seed)
    text = open(a.data, encoding="utf-8").read()
    vtext = open(a.val, encoding="utf-8").read()
    print(f"train {len(text):,} chars | val {len(vtext):,} chars")

    tokp = os.path.join(a.out, "tokenizer.json")
    if os.path.exists(tokp) and "--retrain-tokenizer" not in sys.argv:
        tok = BPE.load(tokp)
        print(f"tokenizer: load ({tok.vocab_size} vocab)")
    else:
        tok = BPE.train(text, vocab_size=a.vocab)
        os.makedirs(a.out, exist_ok=True)
        tok.save(tokp)
        print(f"tokenizer: train ({tok.vocab_size} vocab)")

    # chunked — poora text ek saath encode karne se OOM (exit 137)
    ids = torch.tensor(encode_chunks(tok, text), dtype=torch.long)
    vids = torch.tensor(encode_chunks(tok, vtext), dtype=torch.long)
    print(f"tokens: train {len(ids):,} | val {len(vids):,}")

    cfg = ModelConfig(vocab_size=tok.vocab_size, dim=a.d_model, layers=a.layers,
                      heads=a.heads, kv_heads=a.kv_heads, hidden=a.hidden,
                      max_seq_len=a.block, qk_norm=a.qk_norm)
    m = SEETAL2(cfg)
    print(f"params: {m.n_params():,} | {cfg}")

    v0, p0 = val_loss(m, vids, a.block, a.batch)
    print(f"val (pehle): loss {v0:.3f} ppl {p0:.1f}")

    model = torch.compile(m) if a.compile else m
    hist = train(model, ids, steps=a.steps, block=a.block, batch_size=a.batch,
                 lr=a.lr, seed=a.seed, log_every=max(1, a.steps // 10),
                 val_ids=vids, schedule=a.schedule)

    v1, p1 = val_loss(m, vids, a.block, a.batch)
    print(f"val (baad me): loss {v1:.3f} ppl {p1:.1f} | time {hist['seconds']}s")

    os.makedirs(a.out, exist_ok=True)
    m.save(os.path.join(a.out, "model.pt"))

    rep = {
        "when": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "model": "seetal-llm-2", "cfg": cfg.__dict__,
        "params": int(m.n_params()),
        "train_tokens": int(len(ids)), "val_tokens": int(len(vids)),
        "steps": a.steps, "block": a.block, "batch": a.batch, "lr": a.lr,
        "seed": a.seed, "seconds": hist["seconds"],
        "val_loss_before": round(v0, 4), "val_ppl_before": round(p0, 2),
        "val_loss_after": round(v1, 4), "val_ppl_after": round(p1, 2),
        "train_loss_first": round(hist["loss"][0], 4),
        "train_loss_final": round(hist["final"], 4),
        "note": "chhota model + chhota open corpus — baseline, competence ka saboot nahi",
    }
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "train.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, ensure_ascii=False)
    print("report: reports/train.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
