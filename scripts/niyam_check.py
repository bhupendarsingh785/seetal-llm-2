#!/usr/bin/env python3
"""niyam_check.py — niyam (docs/NIYAM.md) ko machine se jaancho.

    python3 scripts/niyam_check.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd: list[str]) -> tuple[int, str]:
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)[-2500:]


def main() -> int:
    fails = []
    # 1. niyam file
    if not os.path.exists(os.path.join(ROOT, "docs", "NIYAM.md")):
        fails.append("NIYAM.md nahi hai")
    # 2. task ledger
    p = os.path.join(ROOT, "docs", "TASKS.json")
    if not os.path.exists(p):
        fails.append("TASKS.json nahi hai")
    else:
        d = json.load(open(p, encoding="utf-8"))
        if not d.get("tasks"):
            fails.append("TASKS.json khali hai")
    # 3. ledger verify
    rc, out = run([sys.executable, "scripts/evidence_ledger.py", "--verify"])
    if rc != 0 or "0 issues" not in out:
        fails.append("ledger verify fail: " + out[-100:])
    # 4. preflight
    rc, out = run([sys.executable, "scripts/ci_preflight.py"])
    if rc != 0:
        fails.append("preflight fail: " + out[-100:])
    # 5. tests (CI me pytest nahi hota -> unittest)
    rc, out = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    if rc != 0:
        fails.append("tests fail: " + out[-1500:])
    for f in fails:
        print("FAIL", f)
    print("NIYAM OK" if not fails else f"NIYAM FAIL {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
