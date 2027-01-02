#!/usr/bin/env python3
"""self_learning.py — SSMA: Predictive Self-Model + Continual Learning (2 Jan 2027).

Research (AACL 2026 tutorial · CLaaS · "When Continual Learning Moves to Memory"):
  - persistent update hi learning ka proof nahi — **evaluation** chahiye
  - replay buffer (bounded, FIFO) se stability
  - experience: principle-level > instance-level; evidence + provenance
  - forgetting = regression; held-out eval se naapo

    python3 scripts/self_learning.py --demo
"""
from __future__ import annotations

import argparse
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(ROOT, "data", "experience.jsonl")
PRED = os.path.join(ROOT, "data", "self-predictions.jsonl")
MAX_BUF = 200


# ---------- continual learning: experience + replay ----------
def add_experience(task: str, predicted: float, actual: bool, lesson: str = "", evidence: str = "") -> dict:
    """Ek anubhav likho (bounded buffer). predicted = 0..1, actual = sach me hua ya nahi."""
    row = {"ts": int(time.time()), "task": task, "predicted": predicted,
           "actual": bool(actual), "lesson": lesson, "evidence": evidence}
    os.makedirs(os.path.dirname(EXP), exist_ok=True)
    rows = load_experiences()
    rows.append(row)
    rows = rows[-MAX_BUF:]                    # FIFO bound
    with open(EXP, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return row


def load_experiences() -> list:
    if not os.path.exists(EXP):
        return []
    return [json.loads(l) for l in open(EXP, encoding="utf-8") if l.strip()]


def replay(n: int = 5) -> list:
    """recent + random mix (simple deterministic: last n)."""
    rows = load_experiences()
    return rows[-n:]


# ---------- predictive self-model ----------
def predict(task: str) -> float:
    """apne anubhav se success ka anumaan (task ke similar experiences)."""
    rows = [r for r in load_experiences() if r.get("task") == task]
    if not rows:
        return 0.5
    return round(sum(1 for r in rows if r["actual"]) / len(rows), 3)


def record_prediction(task: str, predicted: float, actual: bool) -> dict:
    row = {"ts": int(time.time()), "task": task, "predicted": predicted, "actual": bool(actual)}
    os.makedirs(os.path.dirname(PRED), exist_ok=True)
    with open(PRED, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def prediction_error() -> float:
    """|predicted - actual| ka average (kam = acha self-model)."""
    if not os.path.exists(PRED):
        return 0.0
    rows = [json.loads(l) for l in open(PRED, encoding="utf-8") if l.strip()]
    if not rows:
        return 0.0
    return round(sum(abs(r["predicted"] - (1.0 if r["actual"] else 0.0)) for r in rows) / len(rows), 3)


def demo() -> int:
    add_experience("video_train", 0.7, True, "chamfer loop chala", "log")
    add_experience("video_train", 0.6, False, "OOM se ruka", "log")
    print("predict video_train:", predict("video_train"))
    record_prediction("video_train", predict("video_train"), True)
    print("prediction_error:", prediction_error())
    print("replay:", len(replay(2)))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        return demo()
    print(json.dumps({"experiences": len(load_experiences()), "prediction_error": prediction_error()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
