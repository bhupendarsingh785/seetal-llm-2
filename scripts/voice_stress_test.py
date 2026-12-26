#!/usr/bin/env python3
"""voice_stress_test.py — SEETAL voice system ka stress test (hazaron checks).

    python3 scripts/voice_stress_test.py --n 5000
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import hindi_lang as hl  # noqa: E402
import bhav_vistar as bv  # noqa: E402

PROS = {"prem": (0.95, 1.05), "haasya": (1.08, 1.12), "shok": (0.85, 0.92), "krodh": (1.05, 1.02),
        "utsaah": (1.1, 1.12), "bhay": (1.08, 1.15), "jugupsa": (0.95, 0.95), "vismay": (1.05, 1.12)}


def check_sentence(s: str, words: list[str], phrases: list[str]) -> list[str]:
    errs = []
    if not s or not s.strip():
        errs.append("empty")
        return errs
    if s[-1] not in "।!":
        errs.append("ending")
    if "{" in s or "}" in s:
        errs.append("placeholder")
    if "  " in s:
        errs.append("double-space")
    if not (any(w in s for w in words) or any(p in s for p in phrases)):
        errs.append("no-lex-word")
    if "??" in s or "!!" in s:
        errs.append("punct-repeat")
    return errs


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5000)
    a = ap.parse_args(argv)
    lex = hl.load_lexicon()
    bhavs = list(lex)
    rnd = random.Random(1)
    fails, checked = {}, 0

    # 1) n random sentences
    for i in range(a.n):
        e = bhavs[i % len(bhavs)]
        s = hl.sentence(e, seed=i, lexicon=lex)
        errs = check_sentence(s or "", lex[e]["words"], lex[e]["phrases"])
        checked += 1
        for x in errs:
            fails.setdefault(x, []).append((e, s))

    # 2) vistar sentences
    vs = bv.sentences(3)
    for r in vs:
        checked += 1
        if not r["text"] or r["text"][-1] not in "।!":
            fails.setdefault("vistar-ending", []).append(r)

    # 3) prosody map
    for e, (r, p) in PROS.items():
        checked += 1
        if not (0.8 <= r <= 1.2 and 0.8 <= p <= 1.2):
            fails.setdefault("prosody-range", []).append((e, r, p))

    # 4) lexicon + vistar data checks
    for e, d in lex.items():
        checked += 2
        if len(set(d["words"])) != len(d["words"]):
            fails.setdefault("lex-dup", []).append(e)
        if not d["phrases"]:
            fails.setdefault("lex-empty", []).append(e)
    for r in bv.load():
        checked += 1
        if not (0 <= r["intensity"] <= 1):
            fails.setdefault("intensity-range", []).append(r["upbhav"])

    print("checked", checked, "| fail types", len(fails))
    for k, v in fails.items():
        print(" FAIL", k, len(v), "e.g.", v[:3])
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
