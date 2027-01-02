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



# ---------- world-level upgrade (2 Jan 2027) ----------
def _tok(t: str) -> set:
    import re
    return {w for w in re.findall(r"[\w]+", (t or "").lower()) if len(w) > 2}


def wilson_lcb(ok: int, n: int, z: float = 1.96) -> float:
    """Wilson lower bound — chhote sample par andaza jyada imandaar (overconfident nahi)."""
    if n == 0:
        return 0.0
    p = ok / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
    return round(max(0.0, (c - r) / d), 3)


def predict_similar(task: str, k: int = 5) -> dict:
    """Similar tasks se anumaan (exact match nahi) + Wilson LCB (conservative)."""
    rows = load_experiences()
    if not rows:
        return {"p": 0.5, "n": 0, "lcb": 0.0, "source": "no data"}
    qt = _tok(task)
    scored = []
    for r in rows:
        t = _tok(r.get("task", ""))
        j = len(qt & t) / max(1, len(qt | t))
        scored.append((j, r))
    scored.sort(key=lambda x: -x[0])
    top = [r for j, r in scored[:k] if j > 0] or [r for _, r in scored[:k]]
    ok = sum(1 for r in top if r["actual"])
    n = len(top)
    return {"p": round(ok / n, 3), "n": n, "lcb": wilson_lcb(ok, n),
            "source": f"top-{n} similar"}


def brier() -> float:
    """Brier score (proper scoring rule; kam = acha). ECE se alag."""
    if not os.path.exists(PRED):
        return 0.0
    rows = [json.loads(l) for l in open(PRED, encoding="utf-8") if l.strip()]
    if not rows:
        return 0.0
    return round(sum((r["predicted"] - (1.0 if r["actual"] else 0.0)) ** 2 for r in rows) / len(rows), 4)


def regression_check(before: float, after: float, tol: float = 0.02) -> str:
    """Continual learning ka rule: improvement ke saath regression na ho."""
    if after + tol < before:
        return "REGRESSION"
    if after > before + tol:
        return "IMPROVED"
    return "FLAT"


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
