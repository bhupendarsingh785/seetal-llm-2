#!/usr/bin/env python3
"""resume.py — nayi session me sabse pehle chalao: state + khule task + agla kadam.

    python3 scripts/resume.py
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    print("== SEETAL RESUME ==")
    p = os.path.join(ROOT, "reports", "kaggle-status.json")
    if os.path.exists(p):
        st = json.load(open(p, encoding="utf-8"))
        print(f"kaggle: text={st.get('seetal-gpu-v2')} vaani={st.get('seetal-vaani-train')} "
              f"(checked {st.get('checked_at')})")
    tp = os.path.join(ROOT, "docs", "TASKS.json")
    if os.path.exists(tp):
        d = json.load(open(tp, encoding="utf-8"))
        op = [t for t in d["tasks"] if t.get("status") != "done"]
        print(f"tasks: {len(op)} open / {len(d['tasks'])}")
        for t in op:
            print(f"  #{t['id']} {t['title']}" + (f" — {t['note'][:80]}" if t.get("note") else ""))
    lp = os.path.join(ROOT, "reports", "evidence-ledger.jsonl")
    if os.path.exists(lp):
        n = sum(1 for l in open(lp, encoding="utf-8") if l.strip())
        print(f"ledger: {n} rows")
    print("files: docs/AGLA-KADAM.md · docs/TASKS.json · docs/KAMIYAN-LIST.md · docs/TRAINED-VS-PENDING.md")
    print("pehle: git pull; baad me: tests -> ledger -> commit -> push")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
