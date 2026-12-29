"""shabdawali.py — Hindi shabdawali (word -> phoneme lexicon, 1035 shabd).

Word-level lookup: agar shabd lexicon me hai to uska phoneme wahi se,
warna hindi_g2p se char-level.
"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "data", "hindi-shabdawali.jsonl")
_CACHE: dict | None = None

_PUNCT = "।,.-—!?\"'()[]"


def load(path: str | None = None) -> dict:
    global _CACHE
    if _CACHE is None:
        _CACHE = {}
        p = path or PATH
        if os.path.exists(p):
            for line in open(p, encoding="utf-8"):
                if line.strip():
                    r = json.loads(line)
                    _CACHE[r["word"]] = r["phonemes"]
    return _CACHE


def lookup(word: str) -> str | None:
    return load().get(word.strip(_PUNCT))
