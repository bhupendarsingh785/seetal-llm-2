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


def load(return_errors=False):
    """JSONL padho. Kharab line chup-chaap chhodni NAHI — count karke batao."""
    if not os.path.exists(LOG):
        return ([], 0) if return_errors else []
    out, corrupt = [], 0
    for line in open(LOG, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except Exception:
            corrupt += 1
    return (out, corrupt) if return_errors else out


def metrics():
    """Metrics: total, success rate, avg confidence, error recurrence, corrupt lines."""
    rows, corrupt = load(return_errors=True)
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
        "corrupt_lines": corrupt,
    }


def calibration(rows=None, bins=10):
    """Confidence calibration — Brier score + ECE (reliability diagram).

    Brier = mean((confidence - outcome)^2)   (proper scoring rule; chhota = behtar)
    ECE   = sum_bins (n_b / N) * |avg_conf_b - avg_acc_b|
    """
    if rows is None:
        rows = load()
    pairs = [(float(r.get("confidence", 0)), 1.0 if r.get("result") == "ok" else 0.0)
             for r in rows if r.get("result") in ("ok", "fail")]
    n = len(pairs)
    if n == 0:
        return {"n": 0, "brier": None, "ece": None, "buckets": []}
    brier = sum((c - y) ** 2 for c, y in pairs) / n
    buckets = []
    for i in range(bins):
        lo, hi = i / bins, (i + 1) / bins
        sel = [(c, y) for c, y in pairs
               if (lo <= c < hi) or (i == bins - 1 and c == 1.0)]
        if sel:
            avg_c = sum(c for c, _ in sel) / len(sel)
            acc = sum(y for _, y in sel) / len(sel)
            buckets.append({"lo": round(lo, 2), "hi": round(hi, 2), "n": len(sel),
                            "conf": round(avg_c, 3), "acc": round(acc, 3)})
    ece = sum(b["n"] / n * abs(b["conf"] - b["acc"]) for b in buckets)
    return {"n": n, "brier": round(brier, 4), "ece": round(ece, 4), "buckets": buckets}


# ---------------- task planner (goal -> steps -> state) ----------------
def _prompts():
    """prompts.py loader (prompts/ folder) — lazy import."""
    import prompts as P
    return P


def planner_prompt(goal: str, last_step: str = "", state: str = "") -> str:
    """prompts/planner.md se plan prompt (grounded — missing placeholder error)."""
    return _prompts().render("planner", goal=goal, last_step=last_step or "-", state=state or "-")


def review_prompt(change: str, evidence: str) -> str:
    """prompts/review.md se review prompt."""
    return _prompts().render("review", change=change, evidence=evidence)


TASKS = os.path.join(ROOT, "reports", "tasks.json")
STEP_STATES = ("pending", "in_progress", "done", "failed")


def _load_tasks():
    if not os.path.exists(TASKS):
        return []
    try:
        return json.load(open(TASKS, encoding="utf-8"))
    except Exception:
        return []


def _save_tasks(tasks):
    os.makedirs(os.path.dirname(TASKS), exist_ok=True)
    json.dump(tasks, open(TASKS, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def plan(goal, steps):
    """Goal ko steps me todo — naya task banao, id ke saath wapas do."""
    tasks = _load_tasks()
    tid = max((t.get("id", 0) for t in tasks), default=0) + 1
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    try:
        pv = _prompts().load("planner")["version"]
    except Exception:
        pv = None
    t = {"id": tid, "goal": goal,
         "steps": [{"text": x.strip(), "status": "pending"} for x in steps if x.strip()],
         "created": now, "updated": now, "prompt": {"name": "planner", "version": pv}}
    tasks.append(t)
    _save_tasks(tasks)
    return t


def get_task(tid):
    for t in _load_tasks():
        if t.get("id") == tid:
            return t
    return None


def set_step(tid, idx, status):
    if status not in STEP_STATES:
        raise ValueError(f"status must be one of {STEP_STATES}")
    tasks = _load_tasks()
    for t in tasks:
        if t.get("id") == tid:
            if idx < 1 or idx > len(t["steps"]):
                raise ValueError("step index out of range")
            t["steps"][idx - 1]["status"] = status
            t["updated"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            _save_tasks(tasks)
            return t
    return None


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
    sub.add_parser("calibration")
    sub.add_parser("tasks")
    rp = sub.add_parser("record")
    rp.add_argument("--task", required=True)
    rp.add_argument("--decision", required=True)
    rp.add_argument("--evidence", default="")
    rp.add_argument("--confidence", type=float, default=0.5)
    rp.add_argument("--result", choices=["ok", "fail"], default="ok")
    pp = sub.add_parser("plan")
    pp.add_argument("--goal", required=True)
    pp.add_argument("--steps", required=True, help="steps ';' se alag karo")
    pr = sub.add_parser("prompt")
    pr.add_argument("name", choices=["planner", "review"])
    pr.add_argument("--goal", default="")
    pr.add_argument("--last-step", default="")
    pr.add_argument("--state", default="")
    pr.add_argument("--change", default="")
    pr.add_argument("--evidence", default="")
    sp = sub.add_parser("step")
    sp.add_argument("task_id", type=int)
    sp.add_argument("index", type=int)
    sp.add_argument("status", choices=list(STEP_STATES))
    a = ap.parse_args(argv)

    if a.cmd == "record":
        print(json.dumps(record(a.task, a.decision, a.evidence, a.confidence, a.result),
                         ensure_ascii=False))
        return 0
    if a.cmd == "metrics":
        print(json.dumps(metrics(), indent=1))
        return 0
    if a.cmd == "calibration":
        print(json.dumps(calibration(), indent=1))
        return 0
    if a.cmd == "plan":
        print(json.dumps(plan(a.goal, a.steps.split(";")), ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "prompt":
        if a.name == "planner":
            print(planner_prompt(a.goal, a.last_step, a.state))
        else:
            print(review_prompt(a.change, a.evidence))
        return 0
    if a.cmd == "tasks":
        print(json.dumps(_load_tasks(), ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "step":
        t = set_step(a.task_id, a.index, a.status)
        print(json.dumps(t or {"error": "task not found"}, ensure_ascii=False, indent=1))
        return 0 if t else 1
    print(check_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
