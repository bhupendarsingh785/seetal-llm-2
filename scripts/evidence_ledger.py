#!/usr/bin/env python3
"""evidence_ledger.py — per-task evidence ledger (append-only, JSONL).

    python3 scripts/evidence_ledger.py --add "task" --status VERIFIED_COMPLETE --evidence "..."
    python3 scripts/evidence_ledger.py --list
    python3 scripts/evidence_ledger.py --summary
File: reports/evidence-ledger.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "reports", "evidence-ledger.jsonl")

STATES = ["CREATED", "VALIDATING", "WAITING_FOR_PERMISSION", "CONNECTING", "CONNECTED_UNVERIFIED",
          "EXECUTING", "VERIFYING", "COMPLETED_VERIFIED", "PARTIALLY_COMPLETED", "FAILED",
          "BLOCKED", "UNKNOWN", "VERIFIED_COMPLETE", "NOT_EXECUTED", "UNVERIFIED"]


def record(task, status, executed, verified, evidence, error=None, task_id=None):
    row = {
        "task_id": task_id or str(uuid.uuid4())[:8],
        "execution_id": str(uuid.uuid4())[:8],
        "task": task,
        "status": status,
        "executed": bool(executed),
        "verified": bool(verified),
        "evidence": evidence,
        "error": error,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def load():
    if not os.path.exists(LEDGER):
        return []
    return [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--add")
    ap.add_argument("--status", default="UNVERIFIED")
    ap.add_argument("--evidence", default="")
    ap.add_argument("--executed", action="store_true")
    ap.add_argument("--verified", action="store_true")
    ap.add_argument("--error", default=None)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()

    if a.add:
        if a.status not in STATES:
            print("status galat — ye chalte hain:", ", ".join(STATES))
            return 1
        r = record(a.add, a.status, a.executed, a.verified, a.evidence, a.error)
        print(json.dumps(r, ensure_ascii=False))
        return 0

    rows = load()
    if a.report:
        from collections import defaultdict
        g = defaultdict(list)
        for r in rows:
            g[r["status"]].append(r)
        print("# Task report (evidence ledger)")
        for st in ("VERIFIED_COMPLETE", "PARTIALLY_COMPLETED", "BLOCKED", "NOT_EXECUTED", "FAILED", "UNVERIFIED"):
            if st not in g:
                continue
            print(f"\n## {st} ({len(g[st])})")
            for r in g[st]:
                print(f"- {r['task']} — {r['evidence'][:80]}")
        return 0
    if a.summary:
        from collections import Counter
        print("ledger rows:", len(rows))
        for k, v in Counter(r["status"] for r in rows).most_common():
            print(f"  {k:22} {v}")
        return 0

    for r in rows:
        print(f"{r['timestamp'][:10]} {r['status']:20} {r['task'][:40]:42} ev={r['evidence'][:50]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
