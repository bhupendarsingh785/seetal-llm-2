#!/usr/bin/env python3
"""self_perception.py — SSMA: Multimodal Self-Perception + Identity/Continuity (2 Jan 2027).

Research (SSMA doc · Predictive Processing · Identity & Continuity Engine):
  - apni capability ka **asli** status sensor/device se (dawa se nahi)
  - perception error = predicted vs actual (E = O - O_hat)
  - identity continuity = version history + capability history + goals (system history se)

    python3 scripts/self_perception.py --demo
"""
from __future__ import annotations

import argparse
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SENSE = os.path.join(ROOT, "data", "self-perception.json")
HIST = os.path.join(ROOT, "data", "identity-history.jsonl")


def sense() -> dict:
    """asli device/sensor status (jo hai wahi; nahi to 'unavailable')."""
    out = {}
    # camera/mic: sandbox me nahi -> honestly unavailable
    for dev, path in (("camera", "/dev/video0"), ("microphone", "/dev/snd")):
        out[dev] = "available" if os.path.exists(path) else "unavailable"
    # filesystem / git / python (jo sach me hai)
    out["filesystem"] = "available" if os.access(ROOT, os.W_OK) else "readonly"
    out["git"] = "available" if os.path.isdir(os.path.join(ROOT, ".git")) else "unavailable"
    out["when"] = int(time.time())
    return out


def prediction_error(predicted: dict, actual: dict) -> dict:
    """E = O - O_hat: kitni capabilities ka anumaan galat nikla."""
    diff = {k: {"predicted": predicted.get(k), "actual": actual.get(k)}
            for k in set(predicted) | set(actual)
            if predicted.get(k) != actual.get(k) and k != "when"}
    return {"mismatch": len(diff), "details": diff,
            "error_rate": round(len(diff) / max(1, len(actual)), 3)}


def record(capability: str, status: str, note: str = "") -> dict:
    """capability history — identity continuity ka hissa."""
    row = {"ts": int(time.time()), "capability": capability, "status": status, "note": note}
    with open(HIST, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def history(n: int = 10) -> list:
    if not os.path.exists(HIST):
        return []
    return [json.loads(l) for l in open(HIST, encoding="utf-8") if l.strip()][-n:]


def update_self_model() -> dict:
    """sense() ka result self-model me likho (verified)."""
    s = sense()
    json.dump(s, open(SENSE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k in ("camera", "microphone", "filesystem", "git"):
        record(k, s[k], "self_perception sense()")
    return s


def demo() -> int:
    s = update_self_model()
    print("sense:", json.dumps(s))
    pe = prediction_error({"camera": "available", "microphone": "available"}, s)
    print("prediction_error:", pe["mismatch"], pe["details"])
    print("history:", len(history(5)))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        return demo()
    print(json.dumps(update_self_model(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
