#!/usr/bin/env python3
"""dup_role_check.py — duplicate hatane se PEHLE: kaun si copy system me wired hai?

Kabhi delete nahi karta — sirf batata hai: har duplicate group me kaun referenced hai.
    python3 scripts/dup_role_check.py
Rule: jo copy wired hai (grep me milti hai) wahi rakho; baaki "safe to remove candidate".
"""
from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def refs(rel: str) -> int:
    r = subprocess.run(["grep", "-rl", "--", rel, ".", "--include=*.py", "--include=*.yml",
                        "--include=*.md", "--include=*.json", "--include=*.sh"],
                       cwd=ROOT, capture_output=True, text=True)
    lines = [x for x in r.stdout.splitlines() if x.strip() and not x.endswith(rel)]
    return len(lines)


def main() -> int:
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import dup_scan as ds
    dh, dn = ds.scan()
    print(f"exact duplicate groups: {len(dh)}")
    for h, v in dh.items():
        counts = [(x, refs(x)) for x in v]
        wired = [x for x, c in counts if c > 0]
        print("GROUP:", " | ".join(f"{x} (refs {c})" for x, c in counts))
        print("   -> wired (rakho):", wired or "KOI NAHI")
        for x, c in counts:
            stem = os.path.splitext(os.path.basename(x))[0]
            imp = subprocess.run(["grep", "-rln", f"import {stem}", ".", "--include=*.py"],
                                 cwd=ROOT, capture_output=True, text=True).stdout.strip()
            verdict = "NOT SAFE (wired)" if (c > 0 or imp) else "candidate — tabhi hatao jab tests+CI pass ho"
            print(f"      {x}: {verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
