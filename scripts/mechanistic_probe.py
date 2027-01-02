#!/usr/bin/env python3
"""mechanistic_probe.py — internal states decodable? (linear probe, 2 Jan 2027).

Research (arXiv 2605.08942 · Kadavath 2022): model ke andar ek signal hota hai jo
"main sahi hoon ya nahi" batata hai — **linear probe** se nikaal sakte hain.

Yahan: SEETAL2 (chhota) ke hidden states par linear probe — label = next-token
entropy (high entropy = uncertain). Accuracy batati hai ki internal state me
uncertainty ka signal decodable hai ya nahi.
"""
from __future__ import annotations

import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(steps: int = 60) -> dict:
    try:
        sys.path.insert(0, ROOT)
        import torch
        from seetal_llm_2.model import ModelConfig, SEETAL2
    except Exception as e:
        return {"ok": False, "error": str(e)[:80]}
    torch.manual_seed(0)
    cfg = ModelConfig(vocab_size=64, dim=32, layers=2, heads=4, kv_heads=2, hidden=64, max_seq_len=32)
    m = SEETAL2(cfg).eval()
    # data: random sequences -> hidden state + next-token entropy (uncertainty label)
    xs = torch.randint(0, 64, (40, 16))
    feats, ents_list = [], []
    with torch.no_grad():
        for x in xs:
            h = m.embed(x)                      # (16, 32) — simplest "internal state"
            logits = m.lm_head(h)
            p = torch.softmax(logits, -1)
            ent = -(p * torch.log(p + 1e-9)).sum(-1)          # per position entropy
            feats.append(h.mean(0)); ents_list.append(ent.mean())
    X = torch.stack(feats)
    ents = torch.stack(ents_list)
    y = (ents >= ents.median()).float()          # label: high vs low entropy
    # linear probe
    w = torch.zeros(X.shape[1], requires_grad=True); b = torch.zeros(1, requires_grad=True)
    opt = torch.optim.SGD([w, b], lr=0.5)
    for _ in range(steps):
        p = torch.sigmoid(X @ w + b)
        loss = torch.nn.functional.binary_cross_entropy(p, y)
        opt.zero_grad(); loss.backward(); opt.step()
    acc = ((torch.sigmoid(X @ w + b) > 0.5).float() == y).float().mean().item()
    return {"ok": True, "probe_accuracy": round(acc, 3), "n": int(X.shape[0]),
            "note": ">0.5 = internal state me signal decodable (baseline = majority class)"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=60)
    a = ap.parse_args(argv)
    print(run(a.steps))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
