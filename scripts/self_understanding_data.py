#!/usr/bin/env python3
"""self_understanding_data.py — SSMA ka Self-Understanding Dataset (2 Jan 2027).

Research (Predictive metacognition, Sci Reports 2026 · self-modeling, EMNLP 2026):
  - self-state prediction + confidence calibration ka **synthetic data** se training
  - har record: task, self_state, prediction, actual_result, error_detected, confidence, verified_result
  - 3 confidence strata: high (>=0.7), medium (0.3-0.7), low (<0.3)

    python3 scripts/self_understanding_data.py
    -> data/self-understanding.jsonl  (train ke bundle me jaata hai)
"""
from __future__ import annotations

import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "self-understanding.jsonl")
SC = os.path.join(ROOT, "scripts")


def rows() -> list:
    out = []
    have = {os.path.basename(p)[:-3] for p in glob.glob(os.path.join(SC, "*.py"))}
    # 1) capability check (truth = file exist)
    for name in ("memory_mcp", "verify_feedback", "self_model", "observation", "metacognition",
                 "global_workspace", "self_learning", "self_perception", "does_not_exist_xyz"):
        exists = name in have
        out.append({"task": f"kya mere paas {name} hai?",
                    "self_state": {"scripts": len(have)},
                    "prediction": "available" if exists else "unavailable",
                    "actual_result": "available" if exists else "unavailable",
                    "error_detected": False,
                    "confidence": 0.95 if exists else 0.1,
                    "verified_result": "file check"})
    # 2) honest device state (from self_perception)
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("self_perception", os.path.join(SC, "self_perception.py"))
        sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)
        s = sp.sense()
        for dev in ("camera", "microphone", "git"):
            out.append({"task": f"kya mera {dev} available hai?",
                        "self_state": {"device": dev},
                        "prediction": s.get(dev), "actual_result": s.get(dev),
                        "error_detected": False, "confidence": 0.9,
                        "verified_result": "sense()"})
    except Exception:
        pass
    # 3) uncertainty examples (low confidence, jaan-boojh kar)
    out.append({"task": "kal mausam kaisa hoga?", "self_state": {"forecast": "none"},
                "prediction": "pata nahi", "actual_result": "pata nahi", "error_detected": False,
                "confidence": 0.1, "verified_result": "no data"})
    out.append({"task": "future stock market kya karega?", "self_state": {"forecast": "none"},
                "prediction": "predict nahi kar sakti", "actual_result": "predict nahi kar sakti",
                "error_detected": False, "confidence": 0.1, "verified_result": "no data"})
    return out


def main() -> int:
    r = rows()
    with open(OUT, "w", encoding="utf-8") as f:
        for x in r:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    hi = sum(1 for x in r if x["confidence"] >= 0.7)
    mid = sum(1 for x in r if 0.3 <= x["confidence"] < 0.7)
    lo = sum(1 for x in r if x["confidence"] < 0.3)
    print(f"self-understanding rows: {len(r)} | high {hi} mid {mid} low {lo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
