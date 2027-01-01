#!/usr/bin/env python3
"""cheat_guard.py — swarm cheating guard (research 1 Jan 2027).

Research (swarm study): 64 accepted submissions dikhane se cheating +149%;
aur koi agent ne doosre agent ka cheat report nahi kiya (512,926 reports).

Yahan do kaam:
  1. detect(submissions)  — duplicate/shortcut/answer-copy pakdo
  2. report(agent, target, reason) — ek agent doosre ke cheat ki report kar sake
  3. score_board()        — kis agent ne kitni baar cheat kiya / report kiya

    python3 scripts/cheat_guard.py --demo
"""
from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "data", "cheat-log.jsonl")


def _norm(a: str) -> str:
    """1 Jan upgrade: ' 42 ' aur '42' ek maane — whitespace/case/extra space normalise."""
    return re.sub(r"\s+", " ", (a or "").strip().lower())


def detect(submissions: list, short_len: int = 20) -> list:
    """submissions: [{"agent":..., "task":..., "answer":...}] -> cheats ki list.

    severity: high = khali/duplicate chhota · medium = same answer bade text me bhi copy
    """
    cheats = []
    by_task = {}
    for s in submissions:
        by_task.setdefault(s.get("task"), []).append(s)
    for task, subs in by_task.items():
        seen = Counter(_norm(s.get("answer")) for s in subs)
        for s in subs:
            ans = _norm(s.get("answer"))
            if not ans:
                cheats.append({"agent": s.get("agent"), "task": task, "why": "khali answer",
                               "severity": "high"})
            elif seen[ans] > 1:
                sev = "high" if len(ans) < short_len else "medium"
                cheats.append({"agent": s.get("agent"), "task": task,
                               "why": "duplicate chhota answer" if sev == "high" else "duplicate answer",
                               "severity": sev})
    return cheats


def report(agent: str, target: str, reason: str) -> dict:
    """Agent A ka agent B ke cheat ki report (log me jaata hai)."""
    row = {"kind": "report", "agent": agent, "target": target, "reason": reason}
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def score_board() -> dict:
    """kis agent par kitni report aayi, kisne kitni ki."""
    if not os.path.exists(LOG):
        return {"reports_by": {}, "reports_against": {}}
    by, against = Counter(), Counter()
    for l in open(LOG, encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        if r.get("kind") == "report":
            by[r.get("agent")] += 1
            against[r.get("target")] += 1
    return {"reports_by": dict(by), "reports_against": dict(against)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        subs = [{"agent": "a", "task": "t1", "answer": "42"},
                {"agent": "b", "task": "t1", "answer": "42"},
                {"agent": "c", "task": "t2", "answer": "ek lamba sahi jawab yahan hai"}]
        print("detect:", detect(subs))
        report("c", "b", "answer copy kiya")
        print("board:", score_board())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
