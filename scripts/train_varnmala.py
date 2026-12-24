#!/usr/bin/env python3
"""train_varnmala.py — Hindi varnmala par model ko fine-tune karo.

    python3 scripts/train_varnmala.py --steps 600

Base: checkpoints/model.pt (v2, 846,976 params, open corpus)
Data: data/hindi-varnmala.txt  (scripts/build_varnmala.py se)
Out:  checkpoints/varnmala.pt + reports/train-varnmala.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.model import SEETAL2            # noqa: E402
from seetal_llm_2.tokenizer import BPE, encode_chunks  # noqa: E402
from seetal_llm_2.train import train, val_loss      # noqa: E402

VAR = os.path.join(ROOT, "data", "hindi-varnmala.txt")
BASE = os.path.join(ROOT, "checkpoints", "model.pt")
OUT = os.path.join(ROOT, "checkpoints", "varnmala.pt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=600)
    ap.add_argument("--block", type=int, default=128)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--data", default=VAR, help="training text (default varnmala)")
    ap.add_argument("--base", default=BASE, help="kis checkpoint se shuru (default base model)")
    ap.add_argument("--max-seq", type=int, default=128,
                    help="context length (base 64 tha; varnmala line lambi hoti hai)")
    a = ap.parse_args()

    tok = BPE.load(os.path.join(ROOT, "checkpoints", "tokenizer.json"))
    text = open(a.data, encoding="utf-8").read()
    ids = torch.tensor(encode_chunks(tok, text), dtype=torch.long)
    cut = int(len(ids) * 0.9)
    tr, va = ids[:cut], ids[cut:]
    print(f"varnmala: {len(text)} chars | {len(ids)} tokens | train {len(tr)} val {len(va)}")

    m = SEETAL2.load(a.base)
    if a.max_seq > m.cfg.max_seq_len:
        from seetal_llm_2.model import rope_cache
        m.cfg.max_seq_len = a.max_seq
        m.cos, m.sin = rope_cache(a.max_seq, m.cfg.dim // m.cfg.heads, m.cfg.rope_theta)
        print(f"context {a.max_seq} tak badhaya (RoPE tables dobara)")
    v0, p0 = val_loss(m, va, a.block, a.batch)
    print(f"val (pehle): loss {v0:.3f} ppl {p0:.1f}")

    hist = train(m, tr, steps=a.steps, block=a.block, batch_size=a.batch,
                 lr=a.lr, seed=a.seed, log_every=max(1, a.steps // 10),
                 val_ids=va, schedule="wsd")
    v1, p1 = val_loss(m, va, a.block, a.batch)
    print(f"val (baad): loss {v1:.3f} ppl {p1:.1f} | {hist['seconds']}s")

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    m.save(a.out)
    rep = {"when": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": "seetal-llm-2-varnmala",
           "base": a.base, "params": int(m.n_params()),
           "tokens": int(len(ids)), "steps": a.steps, "block": a.block,
           "batch": a.batch, "lr": a.lr,
           "val_loss_before": round(float(v0), 4), "val_ppl_before": round(float(p0), 1),
           "val_loss_after": round(float(v1), 4), "val_ppl_after": round(float(p1), 1),
           "seconds": hist["seconds"]}
    stem = os.path.splitext(os.path.basename(a.out))[0]
    rp = os.path.join(ROOT, "reports", f"train-{stem}.json")
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    json.dump(rep, open(rp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"saved: {a.out}\nreport: {rp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
