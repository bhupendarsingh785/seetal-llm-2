#!/usr/bin/env python3
"""fetch_model.py — bada model GitHub release se lao (git 100MB limit se bachne ke liye).

    python3 scripts/fetch_model.py [--tag big-model-YYYYMMDD]
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reports", "kaggle-big-model.pt")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="")
    a = ap.parse_args(argv)
    tag = a.tag
    if not tag:
        p = os.path.join(ROOT, "reports", "model-release-tag.txt")
        if os.path.exists(p):
            tag = open(p, encoding="utf-8").read().strip()
    if not tag:
        print("tag nahi mila — --tag do")
        return 2
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = os.path.join(ROOT, "reports", "_mdl")
    os.makedirs(tmp, exist_ok=True)
    r = subprocess.run(["gh", "release", "download", tag, "-R", "bhupendarsingh785/Seetal-store",
                        "-n", "kaggle-big-model.pt", "-D", tmp, "--clobber"], cwd=ROOT)
    if r.returncode != 0:
        print("download fail")
        return 1
    src = os.path.join(tmp, "kaggle-big-model.pt")
    if os.path.exists(src):
        os.replace(src, OUT)
    print("model:", OUT, os.path.getsize(OUT) if os.path.exists(OUT) else "missing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
