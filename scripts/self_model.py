#!/usr/bin/env python3
"""self_model.py — SSMA ka Foundation: Self-Model Engine (2 Jan 2027).

Rule (research): self-report != verified self-knowledge. Isliye self-model
**actual system** se banta hai (files, tests, reports), LLM ke dawa se nahi.

    python3 scripts/self_model.py            # self-model banao + print
    python3 scripts/self_model.py --verify   # claims ko system ke against jaancho
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "self-model.json")


def _exists(p: str) -> bool:
    return os.path.exists(os.path.join(ROOT, p))


def build() -> dict:
    """Self-model — sirf verified facts se."""
    tasks = {}
    tp = os.path.join(ROOT, "docs", "TASKS.json")
    if os.path.exists(tp):
        try:
            t = json.load(open(tp, encoding="utf-8"))
            t = t.get("tasks", t)
            tasks = {"total": len(t),
                     "done": sum(1 for x in t if x.get("status") == "done"),
                     "open": sum(1 for x in t if x.get("status") != "done")}
        except Exception:
            tasks = {}
    scripts = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ROOT, "scripts", "*.py")))
    tests = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
    model = {
        "identity": {"name": "SEETAL", "repo": "seetal-llm-2",
                     "role": "Swag ki dost, AI"},
        "architecture": {
            "scripts": len(scripts),
            "tests_files": len(tests),
            "has_memory": _exists("scripts/memory_mcp.py"),
            "has_verify": _exists("scripts/verify_feedback.py"),
            "has_self_distill": _exists("scripts/self_distill.py"),
            "has_sandbox_health": _exists("scripts/sandbox_health.py"),
            "has_self_model": True,
        },
        "capabilities": {
            "memory_bank": _exists("scripts/memory_mcp.py"),
            "verification": _exists("scripts/verify_feedback.py"),
            "self_distill": _exists("scripts/self_distill.py"),
            "rag_onehop": _exists("scripts/rag_onehop.py"),
            "computer_agent": _exists("scripts/computer_agent.py"),
            "tiny_tts": _exists("scripts/tiny_tts.py"),
        },
        "limitations": [
            # 2 Jan: continuous_monitor.py + night workflow (schedule par khud check) — 24x7 nahi, schedule par
            "monitoring schedule par hota hai (night workflow + cron) — 24x7 nahi",
            "self-report verified nahi — health check se verify karna padta hai",
            "bade 3D datasets abhi sample: Objaverse 30 GLB (Seetal-3d-world/objaverse); Objaverse-XL metadata 796,031; Lyra-SDG 0",
        ],
        "current_state": {"tasks": tasks, "scripts": len(scripts)},
        "goals": ["self-model + metacognition build karna", "training data complete karna"],
        "verified_knowledge": [],       # claims jo test se verify hue
    }
    return model


def verify(model: dict) -> dict:
    """Har claim ko system ke against jaancho (self-report != proof)."""
    checks = {}
    checks["scripts count"] = (model["architecture"]["scripts"] ==
                               len(glob.glob(os.path.join(ROOT, "scripts", "*.py"))))
    for k, p in (("memory_bank", "scripts/memory_mcp.py"), ("verification", "scripts/verify_feedback.py"),
                 ("self_distill", "scripts/self_distill.py"), ("rag_onehop", "scripts/rag_onehop.py")):
        checks[k] = bool(model["capabilities"].get(k)) == _exists(p)
    return {"ok": all(checks.values()), "checks": checks}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args(argv)
    m = build()
    v = verify(m)
    m["verified_knowledge"] = [k for k, ok in v["checks"].items() if ok]
    json.dump(m, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"scripts": m["architecture"]["scripts"], "tests_files": m["architecture"]["tests_files"],
                      "tasks": m["current_state"]["tasks"], "verify": v["ok"]}, ensure_ascii=False))
    return 0 if v["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
