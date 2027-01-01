#!/usr/bin/env python3
"""silent_fail_check.py — chup-chaap fail hone wali jagah pakdo (1 Jan 2027).

Research (cantfail / fail-loud / gatelint / failroute / ruff S110):
  workflow me `|| true`, `pipe` bina pipefail, `continue-on-error`, `set +e`,
  `if: false`, `--exit-zero`, aur Python me `except: pass`, silent fallback,
  contextlib.suppress, masked exception.

    python3 scripts/silent_fail_check.py            # report
    python3 scripts/silent_fail_check.py --json
"""
from __future__ import annotations

import argparse
import ast
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = os.path.join(ROOT, ".github", "workflows")
SC = os.path.join(ROOT, "scripts")
CRITICAL = ("pytest", "python3 -m pytest", "python -m pytest", "niyam_check", "quickcheck",
            "dup_scan", "sandbox_health", "all_data_bundle_check", "silent_fail_check")


def _has_error_key(node) -> bool:
    """return {... 'error' ...} -> chup-chaap nahi, error report hota hai."""
    if isinstance(node, ast.Return) and isinstance(node.value, ast.Dict):
        for k in node.value.keys:
            if isinstance(k, ast.Constant) and isinstance(k.value, str) and "error" in k.value.lower():
                return True
    return False


def _const_return(node) -> bool:
    """return None / 0 / False / [] / '' (bina raise)."""
    if isinstance(node, ast.Return):
        v = node.value
        if v is None:
            return True
        if isinstance(v, ast.Constant) and v.value in (None, 0, False, "", 0.0):
            return True
        if isinstance(v, (ast.List, ast.Dict, ast.Tuple)) and not getattr(v, "elts", None):
            return True
    return False


def _writes_in(node) -> bool:
    """try block me file write / replace hai? (to severity high)"""
    src = ast.dump(node)
    return any(k in src for k in ("'w'", "'a'", "os.replace", "json.dump", "atomic_write", "write_text"))


def py_issues(path: str) -> list:
    out = []
    try:
        tree = ast.parse(open(path, encoding="utf-8").read())
    except Exception:
        return out
    base = os.path.basename(path)
    for n in ast.walk(tree):
        if isinstance(n, ast.ExceptHandler):
            body = n.body
            only = [b for b in body if not isinstance(b, ast.Expr) or not isinstance(getattr(b, "value", None), ast.Constant)]
            sev = "high" if _writes_in(n) else "low"
            if not only or all(isinstance(b, ast.Pass) for b in only):
                out.append({"rule": "no-action", "file": base, "line": n.lineno, "sev": sev,
                            "msg": "except: pass — error gayab"})
            elif len(only) == 1 and _const_return(only[0]) and not _has_error_key(only[0]):
                out.append({"rule": "silent-fallback", "file": base, "line": n.lineno, "sev": "medium",
                            "msg": "except -> constant return, re-raise nahi"})
            elif all(isinstance(b, ast.Continue) for b in only):
                out.append({"rule": "no-action", "file": base, "line": n.lineno, "sev": sev,
                            "msg": "except: continue — error chhup gaya"})
            else:
                # masked: conditional raise + fallthrough
                has_raise = any(isinstance(x, ast.Raise) for x in ast.walk(n))
                has_if = any(isinstance(x, ast.If) for x in ast.walk(n))
                if has_if and not has_raise:
                    out.append({"rule": "masked-exception", "file": base, "line": n.lineno, "sev": "medium",
                                "msg": "except me if hai par raise nahi — fallthrough"})
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Attribute) and f.attr == "suppress":
                out.append({"rule": "silent-suppress", "file": base, "line": n.lineno, "sev": "low",
                            "msg": "contextlib.suppress — error discard"})
    return out


def wf_issues(path: str) -> list:
    out, base = [], os.path.basename(path)
    lines = open(path, encoding="utf-8").read().splitlines()
    for i, l in enumerate(lines, 1):
        s = l.strip()
        if s.startswith("#"):
            continue
        if "|| true" in s and any(c in s for c in CRITICAL):
            out.append({"rule": "or-true", "file": base, "line": i, "sev": "high",
                        "msg": "critical check `|| true` se gagal ho gaya"})
        if "continue-on-error: true" in s:
            out.append({"rule": "continue-on-error", "file": base, "line": i, "sev": "medium",
                        "msg": "step fail ho par green dikhe"})
        if re.search(r"\bset \+e\b", s):
            out.append({"rule": "set-plus-e", "file": base, "line": i, "sev": "high", "msg": "errexit band"})
        if re.search(r"if:\s*false", s):
            out.append({"rule": "if-false", "file": base, "line": i, "sev": "high", "msg": "step disabled"})
        if re.search(r"--exit-zero|--soft-fail", s):
            out.append({"rule": "exit-zero", "file": base, "line": i, "sev": "high", "msg": "scanner ka exit code 0"})
        if "|" in s and "pipefail" not in s and ("pytest" in s or "python3 -m" in s) and "||" not in s:
            if re.search(r"\|\s*(tee|head|tail|grep)\b", s):
                out.append({"rule": "pipe-swallow", "file": base, "line": i, "sev": "medium",
                            "msg": "pipe bina pipefail — fail chhup sakta hai"})
    return out


def check() -> dict:
    issues = []
    for f in sorted(glob.glob(os.path.join(WF, "*.yml"))):
        issues += wf_issues(f)
    for f in sorted(glob.glob(os.path.join(SC, "*.py"))):
        if os.path.basename(f) == "silent_fail_check.py":
            continue
        issues += py_issues(f)
    # critical guards
    kc = os.path.join(WF, "kaggle-check.yml")
    if os.path.exists(kc):
        s = open(kc, encoding="utf-8").read()
        if "fail-safe" not in s:
            issues.append({"rule": "missing-guard", "file": "kaggle-check.yml", "line": 0, "sev": "high",
                           "msg": "unknown status par fail-safe guard nahi"})
        if "seetal-video-train" not in s:
            issues.append({"rule": "missing-guard", "file": "kaggle-check.yml", "line": 0, "sev": "high",
                           "msg": "video kernel slot check me nahi"})
    high = [i for i in issues if i.get("sev") == "high"]
    med = [i for i in issues if i.get("sev") == "medium"]
    low = [i for i in issues if i.get("sev") == "low"]
    return {"ok": not high, "n": len(issues), "high": len(high), "medium": len(med),
            "low": len(low), "issues": issues}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r = check()
    if a.json:
        print(json.dumps(r, ensure_ascii=False))
    else:
        print(f"silent-fail issues: {r['n']} (high {r['high']} / medium {r['medium']} / low {r['low']})")
        for i in r["issues"][:25]:
            print(f"  - [{i['rule']}] {i['file']}:{i['line']} {i['msg']}")
        print("SILENT-FAIL", "OK" if r["ok"] else "PROBLEM")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
