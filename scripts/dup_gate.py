#!/usr/bin/env python3
"""dup_gate.py — duplicate scan ko GATE banao (fail loud, 1 Jan 2027).

dup_scan.py report deta hai; ye gate fail hota hai agar duplicate groups
baseline (13) se zyada ho jayein. Baseline reports/dup-baseline.json me.
"""
from __future__ import annotations
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "reports", "dup-baseline.json")


def main() -> int:
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "dup_scan.py")],
                       capture_output=True, text=True, cwd=ROOT, timeout=300)
    out = r.stdout or ""
    groups = None
    for l in out.splitlines():
        if "content duplicate groups" in l:
            try:
                groups = int(l.split("content duplicate groups:")[1].split("|")[0].strip())
            except Exception:
                pass
    if groups is None:
        print("dup_gate: scan ka output samajh nahi aaya -> FAIL"); return 1
    base = 13
    if os.path.exists(BASE):
        try:
            base = int(json.load(open(BASE, encoding="utf-8")).get("groups", 13))
        except Exception:
            pass
    print(f"dup_gate: groups={groups} baseline={base}")
    if groups > base:
        print("dup_gate: NAYE DUPLICATES -> FAIL"); return 1
    print("dup_gate: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
