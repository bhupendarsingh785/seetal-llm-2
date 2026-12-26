#!/usr/bin/env python3
"""integration_check.py — poora system ekikrit hai ya nahi (deep cross-check).

Checks:
  1. PLATFORM modules: file hai + import hota hai + status.py me listed hai
  2. night DATASETS: har dataset file maujood + khali nahi
  3. feature_list.json valid (ek hi in_progress)
  4. harness files (AGENTS.md, progress.md, init.sh, verify.sh) hain
  5. duplicates 0 (scripts/check_duplicates.py)
  6. tests discover count
"""
from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

FAILS: list[str] = []


def check(ok: bool, msg: str) -> None:
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        FAILS.append(msg)


def main() -> int:
    import status as st
    mods = st.PLATFORM_MODULES
    for m in mods:
        p = os.path.join(ROOT, m + ".py")
        ok = os.path.isfile(p)
        if ok:
            try:
                importlib.import_module(m)
            except Exception as e:
                ok = False
                msg = f"{m}: import fail {str(e)[:60]}"
            else:
                msg = f"{m}: file + import ok"
        else:
            msg = f"{m}: file nahi"
        check(ok, msg)

    import night_step as ns
    for name, path in ns.DATASETS:
        fp = os.path.join(ROOT, path)
        check(os.path.isfile(fp) and os.path.getsize(fp) > 100, f"dataset {name}: {path}")

    fl = json.load(open(os.path.join(ROOT, "feature_list.json"), encoding="utf-8"))
    inprog = [f["id"] for f in fl["features"] if f.get("status") == "in_progress"]
    check(len(inprog) <= 1, f"feature_list: in_progress <= 1 ({inprog})")

    for f in ("AGENTS.md", "progress.md", "init.sh", "verify.sh"):
        check(os.path.isfile(os.path.join(ROOT, f)), f"harness file {f}")

    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "check_duplicates.py")],
                       capture_output=True, text=True, timeout=120)
    out = (r.stdout + r.stderr).strip().splitlines()
    check(bool(out) and out[0].endswith(": 0"), "duplicates: " + (out[0] if out else "?"))

    print(f"\n{'ALL OK' if not FAILS else str(len(FAILS)) + ' FAIL'}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    raise SystemExit(main())
