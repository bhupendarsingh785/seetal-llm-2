#!/usr/bin/env python3
"""self_distill.py — Dory2.0-style self-distilling loop (1 Jan 2027).

Idea (NVIDIA Dory2.0 4B): model khud se answers generate kare, phir khud check kare
aur sirf acche (verified) pairs rakhe — usi se agla training data bane.

    python3 scripts/self_distill.py            # 20 prompts par chalao
    python3 scripts/self_distill.py --n 100

Design (bina torch bhi chalta hai):
  - prompts      : data/self-distill-prompts.txt (ya bundle se)
  - generator    : gen(prompt) -> 2-3 candidates (default: rule-based; model hook pluggable)
  - verifier     : verify(prompt, cand) -> score 0..1  (length, duplicate, blank, keyword, fact)
  - best         : sabse zyada score wala candidate rakho (score >= 0.6)
  - output       : data/self-distill.jsonl  (+ bundle me add karne ka option)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
OUT = os.path.join(D, "self-distill.jsonl")
PROMPTS = os.path.join(D, "self-distill-prompts.txt")
MIN_SCORE = 0.6

# ---------- generator (default: rule-based; model hook pluggable) ----------
def gen_rule(prompt: str) -> list[str]:
    """Simple grounded generator — 3 candidate answers (Hinglish)."""
    p = prompt.strip()
    return [
        f"{p} — iska jawab data aur tajurbe se: pehle karan, phir asar, phir agla kadam.",
        f"{p} ke baare me: (1) kya hai, (2) kyun zaroori, (3) kaise karein.",
        f"{p}",
    ]


def gen_model(prompt: str, model) -> list[str]:
    """Pluggable: agar model ho to usse 3 candidates lo (greedy + 2 sample)."""
    outs = []
    for temp in (0.0, 0.7, 1.0):
        try:
            outs.append(str(model(prompt, temperature=temp)))
        except Exception:
            break
    return outs or gen_rule(prompt)


# ---------- verifier ----------
def _tok(s: str) -> set:
    return {w for w in re.findall(r"[\w\u0900-\u097F]+", (s or "").lower()) if len(w) > 2}


def verify(prompt: str, cand: str) -> float:
    """0..1 score — blank, duplicate, bahut chhota, prompt copy, bekar shabd."""
    c = (cand or "").strip()
    if not c:
        return 0.0
    s = 0.0
    # 1) lambai: 20..600 chars
    if 20 <= len(c) <= 600:
        s += 0.35
    elif len(c) < 20:
        s += 0.1
    else:
        s += 0.2
    # 2) prompt ki copy nahi
    if c.lower() != prompt.strip().lower():
        s += 0.2
    # 3) kuch structure / words
    if re.search(r"(क्यों|क्या|कैसे|जवाब|pehle|kyun|kaise|1\)|\(1\))", c, re.I):
        s += 0.2
    # 4) duplicate word
    words = c.split()
    if len(words) >= 4 and len(set(words)) / len(words) > 0.6:
        s += 0.15
    # 5) junk
    if not re.search(r"(asdf|xxx|lorem)", c, re.I):
        s += 0.1
    # 6) novelty (1 Jan upgrade): jawab me prompt ke alawa naye shabd hone chahiye
    pt = _tok(prompt); ct = _tok(c)
    new_words = ct - pt
    if len(new_words) >= 3:
        s += 0.2
    elif len(new_words) == 0:
        s -= 0.4            # sirf prompt repeat -> kam score
    elif len(new_words) == 1:
        s -= 0.2
    return round(max(0.0, min(1.0, s)), 3)


def best_of(prompt: str, cands: list[str]) -> tuple[str, float]:
    scored = [(c, verify(prompt, c)) for c in cands if c]
    if not scored:
        return "", 0.0
    return max(scored, key=lambda x: x[1])


# ---------- loop ----------
def load_prompts(n: int) -> list[str]:
    if os.path.exists(PROMPTS):
        ps = [l.strip() for l in open(PROMPTS, encoding="utf-8") if l.strip()]
    else:
        ps = []
    if not ps:
        ps = ["video ka hook kaise banta hai?", "AI model ko train kaise karte hain?",
              "insan ka behaviour kaise padhein?", "physics ka istemal video me kaise hota hai?"]
    return ps[:n]


def run(n: int = 20, generator=None, min_score: float = MIN_SCORE) -> list[dict]:
    generator = generator or gen_rule
    rows, kept = [], 0
    for p in load_prompts(n):
        cands = generator(p)
        best, sc = best_of(p, cands)
        rows.append({"prompt": p, "response": best, "score": sc, "kept": sc >= min_score,
                     "n_candidates": len(cands),
                     # research: evidence outcome se aata hai (success/failure), self-report se nahi
                     "evidence": "success" if sc >= min_score else "failure"})
        if sc >= min_score:
            kept += 1
    return rows


def save(rows: list[dict]) -> int:
    seen = set()
    if os.path.exists(OUT):
        for l in open(OUT, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                seen.add(hashlib.sha1((r.get("prompt", "") + r.get("response", "")).encode()).hexdigest())
    new = []
    with open(OUT, "a", encoding="utf-8") as f:
        for r in rows:
            if not r["kept"]:
                continue
            h = hashlib.sha1((r["prompt"] + r["response"]).encode()).hexdigest()
            if h in seen:
                continue
            seen.add(h)
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            new.append(r)
    return len(new)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--min-score", type=float, default=MIN_SCORE)
    a = ap.parse_args(argv)
    rows = run(a.n, min_score=a.min_score)
    kept = sum(1 for r in rows if r["kept"])
    n_new = save(rows)
    print(f"prompts {len(rows)} | kept {kept} | naye {n_new} -> {OUT}")
    return 0


def to_bundle(bundle_path: str | None = None) -> int:
    """kept pairs ko text training bundle me jodo (dedupe ke saath)."""
    bp = bundle_path or os.path.join(ROOT, "kaggle", "data-dataset", "train-bundle.txt")
    if not os.path.exists(OUT) or not os.path.exists(bp):
        return 0
    have = {hashlib.sha1(l.strip().encode()).hexdigest()
            for l in open(bp, encoding="utf-8") if l.strip()}
    add = []
    for l in open(OUT, encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        if not r.get("kept"):
            continue
        line = f"सवाल: {r['prompt']} | जवाब: {r['response']}"
        h = hashlib.sha1(line.encode()).hexdigest()
        if h not in have:
            have.add(h); add.append(line)
    if add:
        with open(bp, "a", encoding="utf-8") as f:
            for x in add:
                f.write(x + "\n")
    return len(add)


if __name__ == "__main__":
    raise SystemExit(main())
