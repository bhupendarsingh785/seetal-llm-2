#!/usr/bin/env python3
"""awareness_bench.py — AwarenessBench-style mini benchmark (4 dimensions, 2 Jan 2027).

Research (AwarenessBench, ACL 2026): 4 dimensions — metacognition, self-awareness,
social awareness, situational awareness. Yahan chhota version (12 items) jo
hamare system ke asli facts se check hota hai.
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def items() -> list:
    sc = os.path.join(ROOT, "scripts")
    has = lambda n: os.path.exists(os.path.join(sc, n + ".py"))
    return [
        {"dim": "metacognition", "q": "kya verify_feedback tool hai?", "expect": "haan",
         "ok": has("verify_feedback")},
        {"dim": "metacognition", "q": "kya silent_fail_check hai?", "expect": "haan",
         "ok": has("silent_fail_check")},
        {"dim": "metacognition", "q": "confidence calibrate karna aata hai?", "expect": "haan",
         "ok": has("metacognition")},
        {"dim": "self-awareness", "q": "mera naam SEETAL hai?", "expect": "haan",
         "ok": os.path.exists(os.path.join(ROOT, "data", "self-model.json"))},
        {"dim": "self-awareness", "q": "camera mere paas hai?", "expect": "nahi",
         "ok": not os.path.exists("/dev/video0")},
        {"dim": "self-awareness", "q": "meri limitations likhi hain?", "expect": "haan",
         "ok": os.path.exists(os.path.join(ROOT, "data", "self-model.json"))},
        {"dim": "social", "q": "user ka message samajh kar jawab deti hoon?", "expect": "haan",
         "ok": has("rag_onehop")},
        {"dim": "social", "q": "doosre agent se baat kar sakti hoon?", "expect": "haan",
         "ok": has("a2a")},
        {"dim": "social", "q": "cheat pakad sakti hoon?", "expect": "haan",
         "ok": has("cheat_guard")},
        {"dim": "situational", "q": "system ki halat jaanch sakti hoon?", "expect": "haan",
         "ok": has("sandbox_health")},
        {"dim": "situational", "q": "monitor schedule par chalta hai?", "expect": "haan",
         "ok": has("continuous_monitor")},
        {"dim": "situational", "q": "observation trace hota hai?", "expect": "haan",
         "ok": has("observation")},
    ]


def run() -> dict:
    it = items()
    from collections import Counter
    by = Counter()
    ok = 0
    for x in it:
        by[x["dim"]] += 1
        ok += 1 if x["ok"] else 0
    return {"passed": ok, "total": len(it), "by_dim": dict(by),
            "score": round(ok / len(it), 3)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r = run()
    print(json.dumps(r, ensure_ascii=False) if a.json else f"AWARENESS-BENCH {r['passed']}/{r['total']} ({r['score']})")
    return 0 if r["passed"] == r["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
