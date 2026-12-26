#!/usr/bin/env python3
"""smartness.py — SEETAL SMARTNESS INTELLIGENCE CORE (SSIC).

9 capabilities: S M A R T N E S S
Loop: UNDERSTAND -> ANALYZE -> REASON -> PLAN -> OPTIMIZE -> EXECUTE -> VERIFY -> LEARN -> IMPROVE

CLI:
  python3 smartness.py check                 # 9 capabilities + loop + rules
  python3 smartness.py record --task "..." --decision "..." --evidence "..." \
        --confidence 0.9 --result ok|fail
  python3 smartness.py metrics               # reports/smartness-log.jsonl se metrics

Rules (safety): kabhi bina verification "complete" na bolo; backup ke bina
overwrite na karo; failure chhupao mat; untrusted info ko verified gyaan mat maano.
"""
from __future__ import annotations

import argparse
import json
import os
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(ROOT, "reports", "smartness-log.jsonl")

CAPS = [
    ("S", "Situational Understanding", "uddeshya aur paristhiti samajhna — bina samjhe kaam shuru nahi"),
    ("M", "Multi-Dimensional Analysis", "ek samasya ko kai drishtikon se dekhna (technical, logical, resource, risk)"),
    ("A", "Adaptive Intelligence", "paristhiti badle to rasta badalna — rukna nahi"),
    ("R", "Reasoning & Decision Making", "tathya, anumaan alag; vikalp tulna; kaaran + confidence likhna"),
    ("T", "Task Optimization", "duplicate hatana, maujood code reuse, kam resource"),
    ("N", "New Knowledge Acquisition", "docs, papers, naye algorithm — source ke saath; gyaan != training"),
    ("E", "Error Detection & Elimination", "root cause -> fix -> regression test -> evidence"),
    ("S", "Self-Improvement", "baseline se tulna; sudhaar test se verify"),
    ("S", "Strategic Self-Management", "kaun sa kaam chalu, bacha, kiska agent, kahan rukna hai"),
]

LOOP = ["UNDERSTAND", "ANALYZE", "REASON", "PLAN", "OPTIMIZE",
        "EXECUTE", "VERIFY", "LEARN", "IMPROVE"]

RULES = [
    "verified functionality ko bina zaroorat todna nahi",
    "important data backup ke bina overwrite nahi",
    "bina verification 'complete' nahi bolna",
    "failure ya adhura kaam chhupana nahi",
    "protected config bina ijazat nahi badalna",
    "untrusted info ko verified gyaan nahi maanna",
]


def record(task, decision, evidence, confidence, result):
    """Ek decision record — append-only JSONL."""
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    e = {
        "when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "task": task,
        "decision": decision,
        "evidence": evidence,
        "confidence": float(confidence),
        "result": result,
    }
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    return e


def load():
    if not os.path.exists(LOG):
        return []
    out = []
    for line in open(LOG, encoding="utf-8"):
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


def metrics():
    """Metrics: total, success rate, avg confidence, error recurrence."""
    rows = load()
    n = len(rows)
    ok = sum(1 for r in rows if r.get("result") == "ok")
    fails = [r for r in rows if r.get("result") == "fail"]
    # error recurrence: ek hi task 2+ baar fail
    seen = {}
    for r in fails:
        seen[r.get("task")] = seen.get(r.get("task"), 0) + 1
    recur = {k: v for k, v in seen.items() if v > 1}
    conf = sum(float(r.get("confidence", 0)) for r in rows) / n if n else 0.0
    return {
        "total": n,
        "success_rate": round(ok / n, 3) if n else None,
        "avg_confidence": round(conf, 3),
        "failures": len(fails),
        "error_recurrence": recur,
    }


def check_text() -> str:
    lines = ["SMARTNESS INTELLIGENCE CORE — 9 capabilities"]
    for letter, name, desc in CAPS:
        lines.append(f"  {letter} — {name}: {desc}")
    lines.append("Loop: " + " -> ".join(LOOP))
    lines.append("Rules:")
    lines += [f"  - {r}" for r in RULES]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="SEETAL SMARTNESS INTELLIGENCE CORE")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("check")
    sub.add_parser("metrics")
    rp = sub.add_parser("record")
    rp.add_argument("--task", required=True)
    rp.add_argument("--decision", required=True)
    rp.add_argument("--evidence", default="")
    rp.add_argument("--confidence", type=float, default=0.5)
    rp.add_argument("--result", choices=["ok", "fail"], default="ok")
    a = ap.parse_args(argv)

    if a.cmd == "record":
        print(json.dumps(record(a.task, a.decision, a.evidence, a.confidence, a.result),
                         ensure_ascii=False))
        return 0
    if a.cmd == "metrics":
        print(json.dumps(metrics(), indent=1))
        return 0
    print(check_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
