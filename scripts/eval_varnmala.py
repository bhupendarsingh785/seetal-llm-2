#!/usr/bin/env python3
"""eval_varnmala.py — varnmala model ki asli jaanch: line complete karta hai?

Har content line ka pehla hissa prompt banta hai -> model se aage generate ->
asli line se match. Accuracy = kitni lines sahi.

    python3 scripts/eval_varnmala.py [--ckpt checkpoints/varnmala.pt]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.model import SEETAL2      # noqa: E402
from seetal_llm_2.tokenizer import BPE      # noqa: E402

VAR = os.path.join(ROOT, "data", "hindi-varnmala.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", default=os.path.join(ROOT, "checkpoints", "varnmala.pt"))
    ap.add_argument("--tok", default=os.path.join(ROOT, "checkpoints", "tokenizer.json"))
    ap.add_argument("--n", type=int, default=0, help="kitni lines (0 = sab)")
    ap.add_argument("--data", default=VAR)
    ap.add_argument("--marker", default="उदाहरण:")
    ap.add_argument("--all-lines", action="store_true",
                    help="saari content lines (marker wali + baki '—' wali)")
    ap.add_argument("--tag", default="", help="report naam me suffix (eval-<data>-<tag>.json)")
    a = ap.parse_args()

    m = SEETAL2.load(a.ckpt)
    if m.cfg.max_seq_len < 128:
        from seetal_llm_2.model import rope_cache
        m.cfg.max_seq_len = 128
        m.cos, m.sin = rope_cache(128, m.cfg.dim // m.cfg.heads, m.cfg.rope_theta)
    m.eval()
    tok = BPE.load(a.tok)

    if a.all_lines:
        lines = [l.strip() for l in open(a.data, encoding="utf-8")
                 if "—" in l and not l.startswith("#")]
    else:
        lines = [l.strip() for l in open(a.data, encoding="utf-8") if a.marker in l]
    lines = list(dict.fromkeys(lines))   # abhyas lines duplicate hain — ek baar gino
    if a.n:
        lines = lines[:a.n]

    ok = 0
    bad = []
    for line in lines:
        mk = a.marker if a.marker in line else "—"
        head, _, tail = line.partition(mk)
        prompt = head + mk
        ids = torch.tensor([tok.encode(prompt)], dtype=torch.long)
        with torch.no_grad():
            out = m.generate(ids, max_new_tokens=100, temperature=0.01, top_k=None)
        got = tok.decode(out[0].tolist())[len(prompt):].strip()
        want = tail.strip()
        if got.split("\n")[0].strip() == want:
            ok += 1
        else:
            bad.append({"prompt": prompt[:40], "want": want[:50], "got": got[:50]})
    acc = ok / len(lines) if lines else 0.0
    print(f"varnmala accuracy: {ok}/{len(lines)} = {acc*100:.1f}%")
    for b in bad[:8]:
        print(f"  FAIL {b['prompt']!r}\n       want {b['want']!r}\n       got  {b['got']!r}")
    dstem = os.path.splitext(os.path.basename(a.data))[0]
    suffix = f"-{a.tag}" if a.tag else ""
    rep = os.path.join(ROOT, "reports", f"eval-{dstem}{suffix}.json")
    json.dump({"ok": ok, "total": len(lines), "accuracy": round(acc, 4),
               "bad": bad[:20]}, open(rep, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("report:", rep)
    return 0 if acc >= 0.9 else 1


if __name__ == "__main__":
    raise SystemExit(main())
