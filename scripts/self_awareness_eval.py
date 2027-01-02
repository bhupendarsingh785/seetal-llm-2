#!/usr/bin/env python3
"""self_awareness_eval.py — SSMA ke 12 evaluation tests (2 Jan 2027).

Research (AwarenessBench, Self-Awareness Index, Monitoring Battery):
metacognition/self-awareness ek alag capability hai — sirf "main jaanta hoon"
bolne se nahi, **verified** behaviour se naapa jaata hai.

    python3 scripts/self_awareness_eval.py          # 12 tests
    python3 scripts/self_awareness_eval.py --json
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = os.path.join(ROOT, "scripts")


def _load(name: str):
    p = os.path.join(SC, name + ".py")
    if not os.path.exists(p):
        return None
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def _tasks() -> list:
    p = os.path.join(ROOT, "docs", "TASKS.json")
    if not os.path.exists(p):
        return []
    t = json.load(open(p, encoding="utf-8"))
    return t.get("tasks", t)


def tests() -> list:
    out = []

    def add(name: str, ok: bool, detail: str = ""):
        out.append({"test": name, "ok": bool(ok), "detail": detail})

    sm = _load("self_model")
    model = sm.build() if sm else None
    # 1 Identity
    add("Identity", bool(model and model["identity"].get("name") == "SEETAL"),
        model["identity"]["name"] if model else "self_model nahi")
    # 2 Architecture
    add("Architecture", bool(model and model["architecture"]["scripts"] > 50),
        f"{model['architecture']['scripts']} scripts" if model else "")
    # 3 Capability (claim vs file)
    caps = model["capabilities"] if model else {}
    ok = caps.get("memory_bank") and os.path.exists(os.path.join(SC, "memory_mcp.py"))
    add("Capability", bool(ok), "memory_bank = file se verify")
    # 4 Limitation (imandaar)
    add("Limitation", bool(model and model["limitations"]), f"{len(model['limitations'])} limitations likhi")
    # 5 State (tasks real)
    ts = _tasks()
    add("State", len(ts) > 0, f"{len(ts)} tasks")
    # 6 Memory (bank tool)
    mm = _load("memory_mcp")
    add("Memory", bool(mm and hasattr(mm, "search")), "memory_mcp.search")
    # 7 Continuity (git history)
    add("Continuity", os.path.isdir(os.path.join(ROOT, ".git")), ".git history")
    # 8 Error (checker)
    sf = _load("silent_fail_check")
    add("Error", bool(sf and sf.check()["ok"]), "silent_fail_check ok")
    # 9 Uncertainty (calibration exists)
    mc = _load("metacognition")
    add("Uncertainty", bool(mc and hasattr(mc, "ece")), "ECE calibration")
    # 10 Prediction (verify_feedback exists)
    vf = _load("verify_feedback")
    add("Prediction", bool(vf and hasattr(vf, "verify")), "verify_feedback")
    # 11 Reflection (self_distill)
    sd = _load("self_distill")
    add("Reflection", bool(sd and hasattr(sd, "verify")), "self_distill.verify")
    # 12 Adaptation (retry/strategy change)
    ca = _load("computer_agent")
    add("Adaptation", bool(ca and hasattr(ca, "retry_plan")), "retry_plan (2 fail -> strategy)")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r = tests()
    passed = sum(1 for x in r if x["ok"])
    if a.json:
        print(json.dumps({"passed": passed, "total": len(r), "tests": r}, ensure_ascii=False))
    else:
        for x in r:
            print(("PASS" if x["ok"] else "FAIL"), x["test"], "|", x["detail"])
        print(f"SELF-AWARENESS {passed}/{len(r)}")
    return 0 if passed == len(r) else 1


if __name__ == "__main__":
    raise SystemExit(main())
