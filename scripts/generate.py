#!/usr/bin/env python3
"""generate.py — checkpoint se text banao.

    python3 scripts/generate.py --ckpt checkpoints/model.pt --prompt "नमस्ते" --tokens 30
"""
from __future__ import annotations

import os
import sys

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.model import SEETAL2     # noqa: E402
from seetal_llm_2.tokenizer import BPE     # noqa: E402


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", default=os.path.join(ROOT, "checkpoints", "model.pt"))
    ap.add_argument("--tok", default=os.path.join(ROOT, "checkpoints", "tokenizer.json"))
    ap.add_argument("--prompt", default="नमस्ते")
    ap.add_argument("--tokens", type=int, default=30)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--top-k", type=int, default=50)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    torch.manual_seed(a.seed)
    m = SEETAL2.load(a.ckpt)
    m.eval()
    tok = BPE.load(a.tok)
    ids = torch.tensor([tok.encode(a.prompt)], dtype=torch.long)
    out = m.generate(ids, max_new_tokens=a.tokens,
                     temperature=a.temperature, top_k=a.top_k)
    print(tok.decode(out[0].tolist()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
