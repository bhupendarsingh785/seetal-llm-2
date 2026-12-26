#!/usr/bin/env python3
"""hindi_lang.py — SEETAL ka apna Hindi bhasha system (shuruaat).

Abhi: bhav (emotion) ke hisab se shabdawali (lexicon) load karta hai.
    python3 scripts/hindi_lang.py prem
    python3 scripts/hindi_lang.py --list
Baad me: varnmala -> shabd -> vakya -> bhav (emotion) wala poora training loop.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEX = os.path.join(ROOT, "data", "hindi-emotion-lexicon.jsonl")


def load_lexicon(path: str = LEX) -> dict:
    """emotion -> {hindi, words, phrases}"""
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            out[d["emotion"]] = d
    return out


def words_for(emotion: str, lexicon: dict | None = None) -> list[str]:
    lex = lexicon or load_lexicon()
    e = lex.get(emotion)
    return list(e["words"]) if e else []


def phrases_for(emotion: str, lexicon: dict | None = None) -> list[str]:
    lex = lexicon or load_lexicon()
    e = lex.get(emotion)
    return list(e["phrases"]) if e else []


def main(argv: list[str]) -> int:
    lex = load_lexicon()
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--list":
        print(" ".join(lex))
        return 0
    e = argv[0]
    if e not in lex:
        print("nahi mila:", e, "| available:", " ".join(lex))
        return 1
    d = lex[e]
    print(d["hindi"], "—", " ".join(d["words"]))
    for p in d["phrases"]:
        print("  ·", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
