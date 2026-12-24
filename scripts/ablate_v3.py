#!/usr/bin/env python3
"""ablate_v3.py — v3 ke naye features ka asli asar naapo.

    python3 scripts/ablate_v3.py --steps 800

Same seed, same data, same steps — sirf ek feature badalta hai.
Report: reports/ablation-v3.json
"""
from __future__ import annotations

import json
import os
import sys
import time

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.tokenizer import BPE, encode_chunks   # noqa: E402
from seetal_llm_v3 import SeetalConfig, SeetalLLM       # noqa: E402
from seetal_llm_v3.train import TrainConfig, train_loop  # noqa: E402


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
    ap.add_argument("--lr", type=float, default=1.65e-3)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()

    tok = BPE.load(os.path.join(ROOT, "checkpoints", "tokenizer.json"))
    text = open(os.path.join(ROOT, "data", "corpus-open.txt"), encoding="utf-8").read()
    vtext = open(os.path.join(ROOT, "data", "corpus-open-val.txt"), encoding="utf-8").read()
    tr = torch.tensor(encode_chunks(tok, text), dtype=torch.long)
    va = torch.tensor(encode_chunks(tok, vtext), dtype=torch.long)

    def make_gb(gen, val_gen):
        def gb(split):
            data, g = (tr, gen) if split == "train" else (va, val_gen)
            ix = torch.randint(0, len(data) - a.block - 1, (a.batch,), generator=g)
            return (torch.stack([data[i:i + a.block] for i in ix]),
                    torch.stack([data[i + 1:i + a.block + 1] for i in ix]))
        return gb

    variants = [
        ("baseline", {"qk_norm": False}),
        ("qk_norm", {"qk_norm": True}),
        ("mtp1", {"qk_norm": False, "mtp_tokens": 1}),
        ("moe", {"qk_norm": False, "mlp_type": "moe", "num_experts": 4, "top_k_experts": 2}),
        ("loops2", {"qk_norm": False, "loops": 2}),
        ("rope_ntk", {"qk_norm": False, "rope_scale_type": "ntk", "rope_scale_factor": 2.0}),
        ("sliding16", {"qk_norm": False, "sliding_window": 16}),
    ]

    out = []
    for name, extra in variants:
        t0 = time.time()
        torch.manual_seed(a.seed)
        cfg = SeetalConfig(vocab_size=tok.vocab_size, dim=a.dim, layers=a.layers,
                           heads=a.heads, kv_heads=a.kv_heads, hidden=a.hidden,
                           max_seq_len=a.block, **extra)
        m = SeetalLLM(cfg)
        gen = torch.Generator().manual_seed(a.seed)
        val_gen = torch.Generator().manual_seed(123)   # same val batches for all
        tcfg = TrainConfig(max_steps=a.steps, batch_size=a.batch, seq_len=a.block,
                           lr=a.lr, schedule="wsd", weight_decay=0.01, beta2=0.999,
                           out_dir=os.path.join(ROOT, "checkpoints-ablate-v3", name),
                           seed=a.seed, eval_every=a.steps, save_every=a.steps,
                           val_batches=8)
        summary = train_loop(m, tcfg, make_gb(gen, val_gen))
        fin = summary["final"]
        out.append({"name": name, "params": int(m.count_parameters()),
                    "val_ce": round(fin["val_ce"], 4),
                    "val_ppl": round(fin["val_ppl"], 2),
                    "seconds": round(time.time() - t0, 1)})
        print(f"{name:12s} val_ce {fin['val_ce']:.4f}  ppl {fin['val_ppl']:.1f}  "
              f"params {m.count_parameters()}  {time.time()-t0:.0f}s", flush=True)

    base = next(r["val_ce"] for r in out if r["name"] == "baseline")
    for r in out:
        r["delta_vs_baseline"] = round(r["val_ce"] - base, 4)
    json.dump({"steps": a.steps, "seed": a.seed, "variants": out},
              open(os.path.join(ROOT, "reports", "ablation-v3.json"), "w"), indent=1)
    print("report: reports/ablation-v3.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
