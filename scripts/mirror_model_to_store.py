#!/usr/bin/env python3
"""mirror_model_to_store.py — bada model seetal-llm-2 release se Seetal-store release me le jao.

    python3 scripts/mirror_model_to_store.py [--tag big-model-YYYYMMDD] [--keep]

Seetal-store = storage repo (main repo light rehta hai).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = "bhupendarsingh785/seetal-llm-2"
DST = "bhupendarsingh785/Seetal-store"
ASSET = "kaggle-big-model.pt"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="")
    ap.add_argument("--keep", action="store_true", help="src release delete mat karo")
    a = ap.parse_args(argv)
    tag = a.tag
    if not tag:
        p = os.path.join(ROOT, "reports", "model-release-tag.txt")
        if os.path.exists(p):
            tag = open(p, encoding="utf-8").read().strip()
    if not tag:
        print("tag nahi mila")
        return 2
    tmp = tempfile.mkdtemp()
    r = subprocess.run(["gh", "release", "download", tag, "-R", SRC, "-n", ASSET,
                        "-D", tmp, "--clobber"], cwd=ROOT)
    if r.returncode != 0:
        print("download fail")
        return 1
    path = os.path.join(tmp, ASSET)
    print("downloaded:", os.path.getsize(path), "bytes")
    subprocess.run(["gh", "release", "view", tag, "-R", DST], capture_output=True)
    r = subprocess.run(["gh", "release", "upload", tag, "-R", DST, path, "--clobber"], cwd=ROOT)
    if r.returncode != 0:
        print("upload fail")
        return 1
    print("mirrored ->", f"https://github.com/{DST}/releases/tag/{tag}")
    if not a.keep:
        subprocess.run(["gh", "release", "delete", tag, "-R", SRC, "--yes"], capture_output=True)
        print("src release deleted (staging clean)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
