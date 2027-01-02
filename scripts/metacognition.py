#!/usr/bin/env python3
"""metacognition.py — SSMA ka Metacognitive + Introspection Engine (2 Jan 2027).

Research:
  - MIRROR / Monitoring Battery: confidence calibration, withdraw delta
    (galat vs sahi par answer wapas lene ka farak) [ICLR 2026, arXiv 2604.15702]
  - LLMs overconfident hote hain; self-report proof nahi
  - AwarenessBench: metacognition ek alag capability hai

    python3 scripts/metacognition.py --demo
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------- 1) confidence calibration (ECE) ----------
def ece(pairs: list, bins: int = 5) -> float:
    """pairs = [(confidence 0..1, correct bool)] -> Expected Calibration Error (kam = acha)."""
    if not pairs:
        return 0.0
    buckets = [[] for _ in range(bins)]
    for conf, ok in pairs:
        i = min(bins - 1, int(conf * bins))
        buckets[i].append((conf, ok))
    total = len(pairs)
    err = 0.0
    for b in buckets:
        if not b:
            continue
        conf = sum(c for c, _ in b) / len(b)
        acc = sum(1 for _, o in b if o) / len(b)
        err += (len(b) / total) * abs(acc - conf)
    return round(err, 4)


# ---------- 2) withdraw delta (monitoring battery metric) ----------
def withdraw_delta(items: list) -> float:
    """items = [{"correct": bool, "withdrawn": bool}] -> galat vs sahi par withdraw rate ka farak."""
    wrong = [x for x in items if not x["correct"]]
    right = [x for x in items if x["correct"]]
    if not wrong or not right:
        return 0.0
    wr = sum(1 for x in wrong if x["withdrawn"]) / len(wrong)
    rr = sum(1 for x in right if x["withdrawn"]) / len(right)
    return round(wr - rr, 3)      # + = sahi selectivity (galat par zyada withdraw)


# ---------- 3) introspection (runtime telemetry, verified) ----------
def telemetry() -> dict:
    """Apni asli halat — files se (dawa se nahi)."""
    out = {}
    sm = os.path.join(ROOT, "data", "self-model.json")
    if os.path.exists(sm):
        try:
            m = json.load(open(sm, encoding="utf-8"))
            out["self_model"] = {"scripts": m["architecture"]["scripts"],
                                 "tasks": m["current_state"].get("tasks")}
        except Exception as e:
            out["self_model"] = f"error: {str(e)[:60]}"
    t = os.path.join(ROOT, "docs", "TASKS.json")
    if os.path.exists(t):
        try:
            ts = json.load(open(t, encoding="utf-8"))
            ts = ts.get("tasks", ts)
            out["tasks"] = {"done": sum(1 for x in ts if x.get("status") == "done"),
                            "open": sum(1 for x in ts if x.get("status") != "done")}
        except Exception:
            pass
    return out


def demo() -> int:
    # overconfident example: 0.9 confidence par sirf 50% sahi
    pairs = [(0.9, True), (0.9, False), (0.6, True), (0.3, False)]
    print("ece:", ece(pairs))
    items = [{"correct": True, "withdrawn": False}, {"correct": True, "withdrawn": False},
             {"correct": False, "withdrawn": True}, {"correct": False, "withdrawn": True}]
    print("withdraw_delta:", withdraw_delta(items))
    print("telemetry:", json.dumps(telemetry(), ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        return demo()
    print(json.dumps(telemetry(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
