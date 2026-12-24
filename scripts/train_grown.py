#!/usr/bin/env python3
"""train_grown.py — v1 ke weights se v2 "grow" karke aage train karo.

Arjun: *"dono llm ko connect rakh taki ek baada llm ban jaye"*

    python3 scripts/train_grown.py --v1 ../sllm/checkpoints/model.npz --steps 2000

Kya hota hai:
  1. bridge.expand(v1) -> v2 model (zero-padding growth, function-preserving)
  2. val loss naapo (v1 jaisa hi hona chahiye — verify!)
  3. v2 ko aage train karo — v1 ka seekha hua kho nahi jaata
  4. checkpoint: checkpoints/grown.pt + reports/train-grown.json
"""
from __future__ import annotations

import json
import os
import sys
import time

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.bridge import expand          # noqa: E402
from seetal_llm_2.tokenizer import BPE, encode_chunks  # noqa: E402
from seetal_llm_2.train import train, val_loss  # noqa: E402


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1", required=True, help="v1 checkpoint (model.npz)")
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "corpus-open.txt"))
    ap.add_argument("--val", default=os.path.join(ROOT, "data", "corpus-open-val.txt"))
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default=os.path.join(ROOT, "checkpoints"))
    a = ap.parse_args()

    tokp = os.path.join(a.out, "tokenizer.json")
    tok = BPE.load(tokp) if os.path.exists(tokp) else BPE.load(
        os.path.join(os.path.dirname(a.v1), "tokenizer.json"))
    print(f"tokenizer: {tok.vocab_size} vocab")

    text = open(a.data, encoding="utf-8").read()
    vtext = open(a.val, encoding="utf-8").read()
    ids = torch.tensor(encode_chunks(tok, text), dtype=torch.long)
    vids = torch.tensor(encode_chunks(tok, vtext), dtype=torch.long)

    m = expand(a.v1)
    print(f"grown: params {m.n_params():,} | {m.cfg}")

    block = m.cfg.max_seq_len
    v0, p0 = val_loss(m, vids, block, a.batch)
    print(f"val (grow ke baad, train se pehle): loss {v0:.3f} ppl {p0:.1f}")

    torch.manual_seed(a.seed)
    hist = train(m, ids, steps=a.steps, block=block, batch_size=a.batch,
                 lr=a.lr, seed=a.seed, log_every=max(1, a.steps // 10),
                 val_ids=vids)

    v1l, p1 = val_loss(m, vids, block, a.batch)
    print(f"val (train ke baad): loss {v1l:.3f} ppl {p1:.1f} | {hist['seconds']}s")

    os.makedirs(a.out, exist_ok=True)
    m.save(os.path.join(a.out, "grown.pt"))
    rep = {
        "when": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "model": "seetal-llm-2-grown", "v1": os.path.basename(a.v1),
        "cfg": m.cfg.__dict__, "params": int(m.n_params()),
        "steps": a.steps, "batch": a.batch, "lr": a.lr, "seconds": hist["seconds"],
        "val_loss_after_grow": round(v0, 4), "val_ppl_after_grow": round(p0, 2),
        "val_loss_after_train": round(v1l, 4), "val_ppl_after_train": round(p1, 2),
        "note": "v1 ke weights se grow kiya, phir aage train — ek hi lineage",
    }
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "train-grown.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, ensure_ascii=False)
    print("report: reports/train-grown.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
