#!/usr/bin/env python3
"""verify_abhyas.py — abhyas (dohrana) ka invariant jaancho.

    python3 scripts/verify_abhyas.py

Checks:
  1. ABHYAS_REPEAT >= 150 (Arjun ka niyam)
  2. abhyas lines ka count == ABHYAS_REPEAT + 1 (1 original + 150 abhyas)
  3. koi aur line duplicate nahi (sirf abhyas lines repeated)
  4. 'अभ्यास क्या है' section maujood hai
  5. eval coverage: kitni content lines 'मतलब:' wali hain
  6. file on disk == build_text() (stale nahi)
"""
from __future__ import annotations

import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_bhavna as bb  # noqa: E402

MIN_REPEAT = 150


def main():
    fails = []
    text = bb.build_text()
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    c = Counter(lines)

    if bb.ABHYAS_REPEAT < MIN_REPEAT:
        fails.append(f"ABHYAS_REPEAT {bb.ABHYAS_REPEAT} < {MIN_REPEAT}")

    want_ab = bb.ABHYAS_REPEAT + bb.BASE_REPEAT + 1      # 150 + 10 + 1 = 161
    want_base = bb.BASE_REPEAT + 1                       # 10 + 1 = 11
    ab_unique = sorted(l for l in c if c[l] >= want_ab)
    if not ab_unique:
        fails.append("koi abhyas line nahi mili")
    for l in ab_unique:
        if c[l] != want_ab:
            fails.append(f"abhyas count {c[l]} != {want_ab}: {l[:50]}")
    rest = [l for l in c if l not in ab_unique and c[l] not in (1, want_base)]
    if rest:
        fails.append(f"{len(rest)} line ka count galat: {rest[0][:50]} ({c[rest[0]]})")

    if "अभ्यास क्या है" not in text:
        fails.append("'अभ्यास क्या है' section gayab")

    content = [l for l in lines if "—" in l]
    uniq = list(dict.fromkeys(content))
    covered = [l for l in uniq if "मतलब:" in l]

    # file on disk stale?
    if os.path.exists(bb.OUT):
        disk = open(bb.OUT, encoding="utf-8").read()
        if disk != text:
            fails.append("file on disk build_text() se alag hai — build_bhavna.py chalao")
    else:
        fails.append(f"file nahi hai: {bb.OUT}")

    ab_chars = sum(len(l) + 1 for l in content if c[l] > 1)
    print(f"ABHYAS_REPEAT: {bb.ABHYAS_REPEAT}")
    print(f"abhyas lines: {len(ab_unique)} x {want_ab} "
          f"({bb.ABHYAS_REPEAT} abhyas + {bb.BASE_REPEAT} baseline + 1 original)")
    print(f"baseline: {sum(1 for l in c if c[l] == want_base)} lines x {want_base}")
    for l in ab_unique:
        print(f"  {c[l]}x | {l[:70]}")
    print(f"lines: {len(lines)} | unique content: {len(uniq)} | "
          f"eval-covered: {len(covered)} | abhyas share: {100 * ab_chars / len(text):.1f}%")
    print(f"FAILS: {len(fails)}")
    for f in fails:
        print("  -", f)
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
