#!/usr/bin/env python3
"""verify.py — Independent Verification Department.

Research Engine se ALAG — ye khud jaanch karta hai.

    python3 research/verify.py              # sab checks
    python3 research/verify.py --json       # sirf JSON

Kya jaanchta hai:
  1. docs      — har research note me title/sources/humare liye/date
  2. formulas  — 278 formula bank ka selftest (physics/chemistry/mathx)
  3. report    — verification.json

Bina verification koi "verified" nahi.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time

LAB = os.path.dirname(os.path.abspath(__file__))
VFY = os.environ.get("SEETAL_VFY", "/tmp/big/vfy")
OUT = os.path.join(LAB, "verification.json")


def _docs_check():
    sys.path.insert(0, LAB)
    import importlib.util
    spec = importlib.util.spec_from_file_location("lab", os.path.join(LAB, "lab.py"))
    lab = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lab)
    files = sorted(f for f in os.listdir(LAB) if f.endswith(".md"))
    bad = []
    for f in files:
        probs = lab.check_doc(os.path.join(LAB, f))
        if probs:
            bad.append({"file": f, "problems": probs})
    return {"files": len(files), "ok": len(files) - len(bad), "bad": bad,
            "pass": not bad}


def _formula_check():
    """278 formula bank ka selftest (agar vfy maujood ho)."""
    if not os.path.isdir(VFY):
        return {"skipped": True, "reason": f"vfy nahi mila: {VFY}"}
    out = {}
    ok = True
    for mod in ("physics", "chemistry", "mathx"):
        f = os.path.join(VFY, mod + ".py")
        if not os.path.exists(f):
            out[mod] = {"error": "file nahi"}
            ok = False
            continue
        try:
            r = subprocess.run([sys.executable, mod + ".py", "selftest"],
                               cwd=VFY, capture_output=True, text=True, timeout=300)
            m = re.search(r"(\d+)/(\d+) pass", r.stdout)
            if m and m.group(1) == m.group(2):
                out[mod] = {"pass": True, "n": int(m.group(1))}
            else:
                out[mod] = {"pass": False, "out": r.stdout[-200:]}
                ok = False
        except Exception as e:
            out[mod] = {"error": str(e)[:100]}
            ok = False
    return {"ok": ok, "modules": out}


def main():
    t0 = time.time()
    docs = _docs_check()
    forms = _formula_check()
    rep = {
        "when": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "docs": docs,
        "formulas": forms,
        "seconds": round(time.time() - t0, 1),
    }
    rep["all_ok"] = bool(docs.get("pass")) and bool(forms.get("ok") or forms.get("skipped"))
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, ensure_ascii=False)

    if "--json" in sys.argv:
        print(json.dumps(rep, indent=1, ensure_ascii=False))
        return 0 if rep["all_ok"] else 1

    print(f"docs: {docs['ok']}/{docs['files']} theek")
    for b in docs["bad"]:
        print(f"  FAIL {b['file']}: {b['problems']}")
    if forms.get("skipped"):
        print(f"formulas: skip ({forms.get('reason')})")
    else:
        for k, v in forms.get("modules", {}).items():
            print(f"  {k:10s} {'OK ' + str(v.get('n')) if v.get('pass') else 'FAIL ' + str(v)[:60]}")
        print("formulas:", "OK" if forms.get("ok") else "FAIL")
    print("ALL OK" if rep["all_ok"] else "PROBLEMS HAIN")
    return 0 if rep["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
