#!/usr/bin/env python3
"""eval_model.py — model ka benchmark (perplexity + SFT accuracy).

    python3 scripts/eval_model.py                 # reports/kaggle-mid-model.pt
    python3 scripts/eval_model.py --ckpt x.pt --sft 20
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.tokenizer import BPE            # noqa: E402
from seetal_llm_v3 import SeetalConfig, SeetalLLM  # noqa: E402


def sft_accuracy(model, tok, n: int = 12) -> float:
    """SFT sawal -> jawab ka pehla hissa match hota hai?"""
    p = os.path.join(ROOT, "data", "hindi-sft.jsonl")
    if not os.path.exists(p):
        return float("nan")
    rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()][:n]
    hit = 0
    for r in rows:
        prompt = "प्रश्न: " + r["prompt"] + "\nउत्तर: "
        ids = torch.tensor([tok.encode(prompt)], dtype=torch.long)
        out = model.generate(ids, max_new_tokens=16, temperature=0.2, top_k=20)
        seq = out[0] if isinstance(out, tuple) else out
        ans = tok.decode(seq[0].tolist())[len(prompt):]
        if r["response"][:12] in ans:
            hit += 1
    return hit / max(1, len(rows))


def val_ce(model, tok, n: int = 20) -> float:
    p = os.path.join(ROOT, "data", "corpus-open-val.txt")
    if not os.path.exists(p):
        return float("nan")
    text = open(p, encoding="utf-8").read()[:20000]
    ids = torch.tensor(tok.encode(text), dtype=torch.long)
    block = 128
    tot, cnt = 0.0, 0
    with torch.no_grad():
        for i in range(0, min(len(ids) - block - 1, n * block), block):
            x = ids[i:i + block].unsqueeze(0)
            y = ids[i + 1:i + block + 1].unsqueeze(0)
            out = model(x, targets=y)
            tot += float(out["ce_loss"].item()); cnt += 1
    return tot / max(1, cnt)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", default=os.path.join(ROOT, "reports", "kaggle-mid-model.pt"))
    ap.add_argument("--tok", default=os.path.join(ROOT, "checkpoints", "tokenizer.json"))
    ap.add_argument("--sft", type=int, default=12)
    ap.add_argument("--out", default=os.path.join(ROOT, "reports", "model-eval.json"))
    a = ap.parse_args(argv)
    ck = torch.load(a.ckpt, map_location="cpu", weights_only=False)
    model = SeetalLLM(SeetalConfig(**ck["model_config"]))
    model.load_state_dict(ck["model_state"]); model.eval()
    tok = BPE.load(a.tok)
    res = {"ckpt": os.path.basename(a.ckpt), "val_ce": val_ce(model, tok),
           "sft_accuracy": sft_accuracy(model, tok, a.sft), "sft_n": a.sft}
    json.dump(res, open(a.out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
