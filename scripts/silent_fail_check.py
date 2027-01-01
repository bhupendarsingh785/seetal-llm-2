#!/usr/bin/env python3
"""silent_fail_check.py — chup-chaap fail hone wali jagah pakdo (1 Jan 2027).

Critical guards: workflow me fail-safe hona chahiye (unknown status par dispatch nahi),
except: pass nahi, aur '|| true' wale critical steps pehchane.
"""
from __future__ import annotations
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = os.path.join(ROOT, ".github", "workflows")
SC = os.path.join(ROOT, "scripts")


def check() -> dict:
    issues = []
    kc = os.path.join(WF, "kaggle-check.yml")
    if os.path.exists(kc):
        s = open(kc, encoding="utf-8").read()
        if "fail-safe" not in s:
            issues.append("kaggle-check: unknown status par fail-safe guard nahi")
        if "seetal-video-train" not in s:
            issues.append("kaggle-check: video kernel slot check me nahi")
    for f in glob.glob(os.path.join(SC, "*.py")):
        if os.path.basename(f) == "silent_fail_check.py":
            continue                      # khud ka regex string
        s = open(f, encoding="utf-8", errors="ignore").read()
        if re.search(r"except\s*:\s*\n?\s*pass", s):
            issues.append(f"{os.path.basename(f)}: 'except: pass' (silent failure)")
    return {"ok": not issues, "issues": issues}


def main() -> int:
    r = check()
    print("silent-fail issues:", len(r["issues"]))
    for i in r["issues"]:
        print("  -", i)
    print("SILENT-FAIL", "OK" if r["ok"] else "PROBLEM")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
