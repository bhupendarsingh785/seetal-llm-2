#!/usr/bin/env python3
"""grpo.py — RLVR (GRPO) training: reward verifier se policy ko sudharo.

    python3 scripts/grpo.py --steps 20 --ckpt reports/kaggle-mid-model.pt
Plan: docs/ASALI-TRAINING-PLAN.md (Stage 3). Reward: scripts/reward.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from reward import group_advantages, reward  # noqa: E402
from seetal_llm_2.tokenizer import BPE  # noqa: E402
from seetal_llm_v3 import SeetalConfig, SeetalLLM  # noqa: E402


def load_prompts(path: str) -> list[dict]:
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def seq_logprob(model, ids: torch.Tensor, start: int) -> torch.Tensor:
    """gen tokens (start..) ka sum log-prob (grad ke saath)."""
    out = model(ids)
    logp = torch.log_softmax(out["logits"][0].float(), dim=-1)
    tgt = ids[0, 1:]
    lp = logp[:-1].gather(-1, tgt.unsqueeze(-1)).squeeze(-1)
    return lp[start - 1:].sum()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", default=os.path.join(ROOT, "reports", "kaggle-mid-model.pt"))
    ap.add_argument("--tok", default=os.path.join(ROOT, "checkpoints", "tokenizer.json"))
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "hindi-sft.jsonl"))
    ap.add_argument("--steps", type=int, default=20)
    ap.add_argument("--group", type=int, default=4, help="GRPO: per prompt completions")
    ap.add_argument("--max-new", type=int, default=24)
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--out", default=os.path.join(ROOT, "reports", "grpo-report.json"))
    a = ap.parse_args(argv)

    ck = torch.load(a.ckpt, map_location="cpu", weights_only=False)
    model = SeetalLLM(SeetalConfig(**ck["model_config"]))
    model.load_state_dict(ck["model_state"])
    model.train()
    tok = BPE.load(a.tok)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr)
    rows = load_prompts(a.data)
    hist = []
    for step in range(a.steps):
        r = rows[step % len(rows)]
        prompt = "प्रश्न: " + r["prompt"] + "\nउत्तर: "
        ids = torch.tensor([tok.encode(prompt)], dtype=torch.long)
        plen = ids.shape[1]
        gens, rews = [], []
        for _ in range(a.group):
            out = model.generate(ids, max_new_tokens=a.max_new, temperature=0.8, top_k=50)
            seq = out[0] if isinstance(out, tuple) else out
            text = tok.decode(seq[0].tolist())[len(prompt):]
            gens.append(seq)
            rews.append(reward(text, r["response"]))
        adv = group_advantages(rews)
        terms = []
        for seq, ad in zip(gens, adv):
            if ad == 0.0 or seq.shape[1] <= plen:
                continue
            terms.append(-ad * seq_logprob(model, seq, plen))
        if terms:                       # sab advantage 0 -> koi update nahi
            loss = torch.stack(terms).mean()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            loss_val = float(loss.detach())
        else:
            loss_val = 0.0
        hist.append({"step": step, "reward_mean": sum(rews) / len(rews),
                     "reward_max": max(rews), "loss": loss_val})
        if step % 5 == 0 or step == a.steps - 1:
            print(hist[-1])
    json.dump({"steps": a.steps, "group": a.group, "lr": a.lr, "history": hist},
              open(a.out, "w", encoding="utf-8"), indent=1)
    print("report:", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
