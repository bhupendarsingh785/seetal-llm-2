#!/usr/bin/env python3
"""vaani_textgen.py — SEETAL VAANI (apna Hindi TTS) ka pehla data step.

hindi_lang.py ke bhav + template se sentences banata hai, emotion label ke saath.
    python3 scripts/vaani_textgen.py            # data/vaani-sentences.jsonl
    python3 scripts/vaani_textgen.py --n 40
Output line: {"text": "...", "emotion": "shok", "lang": "hi"}
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import hindi_lang as hl  # noqa: E402

OUT = os.path.join(ROOT, "data", "vaani-sentences.jsonl")

# topic words per bhav (vakya me daalne ke liye) — aage bada hoga
TOPICS = {
    "prem": ["तुम्हारी बात", "इस याद", "इस मुलाकात", "इस बात"],
    "haasya": ["ये बात", "ये किस्सा", "ये मज़ाक", "इस बात"],
    "shok": ["इस खबर", "इस बात", "इस जुदाई", "इस रात"],
    "krodh": ["इस बात", "इस सलूक", "इस झूठ", "इस हरकत"],
    "utsaah": ["इस काम", "इस शुरुआत", "इस जीत", "इस सफर"],
    "bhay": ["इस रात", "इस आवाज़", "इस खबर", "इस रास्ते"],
    "jugupsa": ["इस बात", "इस हरकत", "इस झूठ", "इस गंदगी"],
    "vismay": ["इस नज़ारे", "इस बात", "इस खबर", "इस कमाल"],
    "chinta": ["इस बात", "इस खबर", "इस रात", "इस सोच"],
    "lajja": ["इस बात", "इस गलती", "इस बातचीत", "इस सवाल"],
}


def build(n: int = 40) -> list[dict]:
    lex = hl.load_lexicon()
    rows, seen = [], set()
    for emo in lex:
        topics = TOPICS.get(emo, ["इस बात"])
        for i in range(n * 6):
            if sum(1 for r in rows if r["emotion"] == emo) >= n:
                break
            t = topics[i % len(topics)]
            s = hl.sentence(emo, t, seed=1000 + i, lexicon=lex)
            if not s or s in seen:
                continue
            seen.add(s)
            rows.append({"text": s, "emotion": emo, "lang": "hi"})
    return rows


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    rows = build(a.n)
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(rows)} sentences -> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
