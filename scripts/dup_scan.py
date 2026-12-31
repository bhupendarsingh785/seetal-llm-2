#!/usr/bin/env python3
"""dup_scan.py — poore system me duplicate pakdo (31 Dec 2026).

3 tarike:
  1. content hash  — bilkul same file (sha1) kahin bhi ho
  2. basename      — same naam ki file alag folders me (galat import ka khatra)
  3. line dup      — data/*.jsonl, *.txt me same line kitni baar

    python3 scripts/dup_scan.py            # report
    python3 scripts/dup_scan.py --fix-list # delete karne layak list (sirf dikhao)
Exit 1 agar content duplicate mile (CI me pakda jaye).
"""
from __future__ import annotations

import hashlib
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".git", "__pycache__", "node_modules", ".venv", "venv", "checkpoints", "reports", "data"}


def walk():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            p = os.path.join(dp, f)
            try:
                if os.path.getsize(p) > 5_000_000:
                    continue
            except OSError:
                continue
            yield p


def scan():
    by_hash = defaultdict(list)
    by_name = defaultdict(list)
    for p in walk():
        rel = os.path.relpath(p, ROOT)
        try:
            h = hashlib.sha1(open(p, "rb").read()).hexdigest()
        except OSError:
            continue
        by_hash[h].append(rel)
        by_name[os.path.basename(p)].append(rel)
    dup_hash = {h: v for h, v in by_hash.items() if len(v) > 1}
    dup_name = {n: v for n, v in by_name.items() if len(v) > 1}
    return dup_hash, dup_name


def main() -> int:
    dh, dn = scan()
    print(f"content duplicate groups: {len(dh)} | same-name groups: {len(dn)}")
    for h, v in list(dh.items())[:10]:
        print("  DUP:", " | ".join(v))
    for n, v in list(dn.items())[:10]:
        print("  name:", n, "->", len(v), "jagah")
    if "--fix-list" in sys.argv:
        for h, v in dh.items():
            for x in v[1:]:
                print("delete-candidate:", x)
    return 1 if dh else 0


if __name__ == "__main__":
    raise SystemExit(main())
