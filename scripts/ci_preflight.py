#!/usr/bin/env python3
"""ci_preflight.py — CI fail hone se pehle pakdo: missing deps, git me na aayi files.

    python3 scripts/ci_preflight.py
Exit 1 agar koi zaroori cheez missing ho.
"""
from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# tests jinse ye files chahiye (git me honi chahiye)
NEEDED_FILES = [
    "data/video-models.json",
    "data/video-sft.jsonl",
    "data/hindi-sft.jsonl",
    "data/hindi-shabdawali.jsonl",
    "data/vaani-voices.json",
    "prompts/system.md",
    "checkpoints/tokenizer.json",
    "reports/kaggle-mid-model.pt",
]

# import jo CI me chalna chahiye (optional nahi)
NEEDED_MODULES = ["numpy", "tokenizers", "torch"]


def tracked(path: str) -> bool:
    r = subprocess.run(["git", "ls-files", "--error-unmatch", path],
                       cwd=ROOT, capture_output=True)
    return r.returncode == 0


def main() -> int:
    fails = []
    for f in NEEDED_FILES:
        if not os.path.exists(os.path.join(ROOT, f)):
            fails.append(f"MISSING FILE: {f}")
        elif not tracked(f):
            fails.append(f"NOT IN GIT (gitignore?): {f}")
    for m in NEEDED_MODULES:
        try:
            __import__(m)
        except Exception as e:
            fails.append(f"IMPORT FAIL: {m} ({str(e)[:60]})")
    for f in fails:
        print("FAIL", f)
    if fails:
        print(f"preflight: {len(fails)} fail")
        return 1
    print(f"preflight OK ({len(NEEDED_FILES)} files, {len(NEEDED_MODULES)} modules)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
