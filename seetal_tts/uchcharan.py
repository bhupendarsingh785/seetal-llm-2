"""uchcharan.py — shabd ka uchcharan: kaun sa swar, kaun si matra, kaise bolna hai.

    describe("कमल") -> [ {akshar, swar, matra, kaise_bolo, ipa}, ... ]
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(ROOT, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "scripts"))

import hindi_g2p as g2p  # noqa: E402

DATA = os.path.join(ROOT, "data")

SWAR = {}      # "अ" -> {...}
MATRA = {}     # "ा" -> {...}
NIYAM = []


def _load():
    if SWAR:
        return
    p = os.path.join(DATA, "hindi-swar-uchcharan.jsonl")
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                SWAR[r["swar"]] = r
    p = os.path.join(DATA, "hindi-matra-uchcharan.jsonl")
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                MATRA[r["matra"]] = r
    p = os.path.join(DATA, "hindi-uchcharan-niyam.jsonl")
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                NIYAM.append(json.loads(l))


MATRA_SWAR = {"ा": "आ", "ि": "इ", "ी": "ई", "ु": "उ", "ू": "ऊ", "ृ": "ऋ",
              "े": "ए", "ै": "ऐ", "ो": "ओ", "ौ": "औ"}
VOWEL_SIGNS = set(MATRA_SWAR) | {"ं", "ँ", "ः", "्"}


def describe(word: str) -> list[dict]:
    """Devanagari shabd -> akshar list with swar/matra/kaise_bolo."""
    _load()
    out = []
    i = 0
    n = len(word)
    while i < n:
        ch = word[i]
        if ch in VOWEL_SIGNS:
            i += 1
            continue
        akshar = ch
        i += 1
        matra = None
        while i < n and word[i] in VOWEL_SIGNS:
            m = word[i]
            akshar += m
            if m in MATRA_SWAR and matra is None:
                matra = m
            i += 1
        if matra:
            swar_ch = MATRA_SWAR[matra]
            m = MATRA.get(matra, {})
            out.append({"akshar": akshar, "swar": swar_ch,
                        "swar_kaise_bolo": SWAR.get(swar_ch, {}).get("kaise_bolo", ""),
                        "matra": matra, "matra_kaise_bolo": m.get("kaise_bolo", "")})
        elif akshar.endswith("्"):
            out.append({"akshar": akshar, "swar": None, "matra": "्",
                        "matra_kaise_bolo": MATRA.get("्", {}).get("kaise_bolo", "")})
        else:
            swar_ch = "अ"
            out.append({"akshar": akshar, "swar": swar_ch,
                        "swar_kaise_bolo": SWAR.get(swar_ch, {}).get("kaise_bolo", ""),
                        "matra": None, "matra_kaise_bolo": ""})
    return out


def ipa(word: str) -> str:
    return g2p.word_to_phonemes(word)


def rules() -> list[dict]:
    _load()
    return list(NIYAM)
