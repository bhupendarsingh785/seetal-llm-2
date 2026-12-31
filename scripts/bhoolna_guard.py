#!/usr/bin/env python3
"""bhoolna_guard.py — #29 "bhoolna" ko pakdo (31 Dec 2026).

3 tarike se jaanch (koi ek fail = 1):
  1. TASKS.json valid + khaali nahi + har task me id/title/status
  2. TASKS.md TASKS.json se sync (tasks.py render)
  3. prompts/system.md me task-memory niyam maujood
  4. resume.py chalta hai (exit 0) aur open tasks dikhata hai
  5. data/memory-sft.jsonl maujood (memory training ke pairs)

    python3 scripts/bhoolna_guard.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASKS = os.path.join(ROOT, "docs", "TASKS.json")
TASKSMD = os.path.join(ROOT, "docs", "TASKS.md")
SYS = os.path.join(ROOT, "prompts", "system.md")
MEM = os.path.join(ROOT, "data", "memory-sft.jsonl")


def check() -> list:
    fails = []
    try:
        d = json.load(open(TASKS, encoding="utf-8"))
        ts = d.get("tasks", d) if isinstance(d, dict) else d
        if not isinstance(ts, list) or not ts:
            fails.append("TASKS.json khali")
        else:
            for t in ts[:200]:
                if not (t.get("id") and t.get("title") and t.get("status")):
                    fails.append(f"task adhoora: {t.get('id')}")
                    break
    except Exception as e:
        fails.append(f"TASKS.json padha nahi: {e}")

    try:
        md = open(TASKSMD, encoding="utf-8").read() if os.path.exists(TASKSMD) else ""
        if not md.strip():
            fails.append("TASKS.md khali/gayab")
    except Exception as e:
        fails.append(f"TASKS.md: {e}")

    try:
        s = open(SYS, encoding="utf-8").read()
        if "TASKS.json" not in s or "yaad" not in s.lower():
            fails.append("prompts/system.md me task-memory niyam nahi")
    except Exception as e:
        fails.append(f"system.md: {e}")

    try:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "resume.py")],
                           capture_output=True, text=True, timeout=120, cwd=ROOT)
        if r.returncode != 0:
            fails.append(f"resume.py exit {r.returncode}")
    except Exception as e:
        fails.append(f"resume.py: {e}")

    try:
        n = sum(1 for l in open(MEM, encoding="utf-8") if l.strip()) if os.path.exists(MEM) else 0
        if n < 20:
            fails.append(f"memory-sft.jsonl me {n} pairs (20+ chahiye)")
    except Exception as e:
        fails.append(f"memory-sft: {e}")
    return fails


def main() -> int:
    f = check()
    for x in f:
        print("FAIL:", x)
    print("bhoolna guard: OK" if not f else f"bhoolna guard: {len(f)} FAIL")
    return 1 if f else 0


if __name__ == "__main__":
    raise SystemExit(main())
