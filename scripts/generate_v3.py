#!/usr/bin/env python3
"""generate_v3.py — v3 checkpoint se text banao.

    python3 scripts/generate_v3.py --ckpt checkpoints-v3/model.pt --prompt "नमस्ते"
"""
from __future__ import annotations

import argparse
import os
import sys

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.tokenizer import BPE              # noqa: E402
from seetal_llm_v3 import SeetalConfig, SeetalLLM   # noqa: E402


def load_v3(path):
    ck = torch.load(path, map_location="cpu", weights_only=False)
    cfg = SeetalConfig(**ck["model_config"])
    m = SeetalLLM(cfg)
    m.load_state_dict(ck["model_state"])
    m.eval()
    return m


def main():
    ap = argparse.ArgumentParser()
    _trained = os.path.join(ROOT, "reports", "kaggle-mid-model.pt")
    _default = _trained if os.path.exists(_trained) else os.path.join(ROOT, "checkpoints-v3", "model.pt")
    ap.add_argument("--ckpt", default=_default)
    ap.add_argument("--tok", default=os.path.join(ROOT, "checkpoints", "tokenizer.json"))
    ap.add_argument("--prompt", default="नमस्ते")
    ap.add_argument("--tokens", type=int, default=40)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--top-k", type=int, default=50)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    torch.manual_seed(a.seed)
    m = load_v3(a.ckpt)
    tok = BPE.load(a.tok)
    ids = torch.tensor([tok.encode(a.prompt)], dtype=torch.long)
    out, ents = m.generate(ids, max_new_tokens=a.tokens, temperature=a.temperature,
                           top_k=a.top_k, return_confidence=True)
    print(tok.decode(out[0].tolist()))
    if ents:
        print(f"mean entropy: {sum(ents) / len(ents):.2f} nats")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
