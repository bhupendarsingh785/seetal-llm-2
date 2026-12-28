#!/usr/bin/env python3
"""hindi_g2p.py — Hindi (Devanagari) shabd -> phoneme (IPA-ish) string.

VAANI stage 2: "har shabd ke hisaab se bolna" — akshar se dhwani.

    python3 scripts/hindi_g2p.py नमस्ते
    python3 scripts/hindi_g2p.py --sentence "यह बात चुभ रही है"
    python3 scripts/hindi_g2p.py --file data/vaani-sentences.jsonl | head

Rules (simple, tested):
  - consonant + matra -> consonant + vowel
  - consonant without matra -> consonant + schwa (ə)
  - **schwa deletion**: word ke aakhir ka schwa hatta hai (लड़क → ləɽək)
  - anusvar (ं) -> nasalization (◌̃), chandrabindu (ँ) -> ◌̃
  - visarga (ः) -> h
  - nukta letters: क़ ख़ ग़ ज़ ड़ ढ़ फ़
"""
from __future__ import annotations

import json
import os
import sys

# consonant -> IPA
CONS = {
    "क": "k", "ख": "kʰ", "ग": "g", "घ": "ɡʱ", "ङ": "ŋ",
    "च": "tʃ", "छ": "tʃʰ", "ज": "dʒ", "झ": "dʒʱ", "ञ": "ɲ",
    "ट": "ʈ", "ठ": "ʈʰ", "ड": "ɖ", "ढ": "ɖʱ", "ण": "ɳ",
    "त": "t̪", "थ": "t̪ʰ", "द": "d̪", "ध": "d̪ʱ", "न": "n",
    "प": "p", "फ": "pʰ", "ब": "b", "भ": "bʱ", "म": "m",
    "य": "j", "र": "r", "ल": "l", "व": "ʋ",
    "श": "ʃ", "ष": "ʂ", "स": "s", "ह": "h",
    "क़": "q", "ख़": "x", "ग़": "ɣ", "ज़": "z", "ड़": "ɽ", "ढ़": "ɽʱ", "फ़": "f",
    "ॿ": "b", "य़": "j",
}
# independent vowels
VOW_IND = {
    "अ": "ə", "आ": "aː", "इ": "ɪ", "ई": "iː", "उ": "ʊ", "ऊ": "uː",
    "ऋ": "rɪ", "ए": "eː", "ऐ": "ɛː", "ओ": "oː", "औ": "ɔː", "ऑ": "ɔ",
}
# matras
VOW_SIGN = {
    "ा": "aː", "ि": "ɪ", "ी": "iː", "ु": "ʊ", "ू": "uː",
    "ृ": "rɪ", "े": "eː", "ै": "ɛː", "ो": "oː", "ौ": "ɔː", "ॉ": "ɔ",
}
SCHWA = "ə"
NASAL = "\u0303"
NUKTA = "\u093c"
HALANT = "\u094d"
CANDS = set(CONS) | set(VOW_IND) | set(VOW_SIGN)


def _is_cons(ch: str) -> bool:
    return ch in CONS


def word_to_phonemes(word: str) -> str:
    """Ek shabd (Devanagari) -> phoneme string. Non-Devanagari waise hi rehta hai."""
    out: list[str] = []
    i, n = 0, len(word)
    pending_schwa = False
    while i < n:
        ch = word[i]
        if ch == NUKTA:
            i += 1
            continue
        if ch == HALANT:
            # pichhle consonant ka schwa hata do
            if pending_schwa and out:
                pending_schwa = False
            i += 1
            continue
        if ch in VOW_IND:
            if pending_schwa:
                pending_schwa = False
            out.append(VOW_IND[ch])
            i += 1
            continue
        if ch in VOW_SIGN:
            # matra: pichhle consonant ka schwa replace
            if pending_schwa:
                pending_schwa = False
            out.append(VOW_SIGN[ch])
            i += 1
            continue
        if ch in CONS:
            if pending_schwa:
                out.append(SCHWA)
            out.append(CONS[ch])
            pending_schwa = True
            i += 1
            continue
        if ch in ("ं", "ँ"):
            out.append(NASAL)
            i += 1
            continue
        if ch == "ः":
            out.append("h")
            i += 1
            continue
        # koi aur char (space, punctuation, latin) — waise hi
        if pending_schwa:
            out.append(SCHWA)
            pending_schwa = False
        out.append(ch)
        i += 1
    # word-final schwa deletion
    if pending_schwa:
        pending_schwa = False
    return "".join(out)


def sentence_to_phonemes(text: str) -> str:
    return " ".join(word_to_phonemes(w) for w in text.split())


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print("usage: hindi_g2p.py <word> | --sentence \"...\" | --file x.jsonl")
        return 2
    if a[0] == "--sentence":
        print(sentence_to_phonemes(" ".join(a[1:])))
        return 0
    if a[0] == "--file":
        for line in open(a[1], encoding="utf-8"):
            r = json.loads(line)
            print(r.get("emotion", ""), "|", r.get("text", "")[:60], "|", sentence_to_phonemes(r.get("text", ""))[:80])
        return 0
    for w in a:
        print(w, "->", word_to_phonemes(w))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
