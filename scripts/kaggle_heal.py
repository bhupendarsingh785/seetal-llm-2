#!/usr/bin/env python3
"""kaggle_heal.py — kernel ERROR ho to apne aap re-push (bounded retry).

    python3 scripts/kaggle_heal.py          # check + heal
    python3 scripts/kaggle_heal.py --dry    # sirf batao, push mat karo

Niyam:
  - status ERROR / CANCEL -> heal (ek din me max 2 baar)
  - attempts: reports/kaggle-heal.json
  - push: kaggle kernels push -p kaggle/kernel2
"""
from __future__ import annotations

import datetime
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUS = os.path.join(ROOT, "reports", "kaggle-status.json")
HEAL = os.path.join(ROOT, "reports", "kaggle-heal.json")
KERNEL_DIR = os.path.join(ROOT, "kaggle", "kernel2")
MAX_PER_DAY = 2
BAD = ("ERROR", "CANCEL")


def should_heal(status: str, attempts_today: int, max_per_day: int = MAX_PER_DAY) -> bool:
    """Pure decision: heal tabhi jab status kharab ho aur aaj ki koshish baaki ho."""
    return str(status).upper() in BAD and attempts_today < max_per_day


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    dry = "--dry" in args

    today = datetime.date.today().isoformat()
    state = {}
    if os.path.exists(HEAL):
        try:
            state = json.load(open(HEAL, encoding="utf-8"))
        except Exception:
            state = {}
    attempts = int(state.get(today, 0))

    status = "UNKNOWN"
    if os.path.exists(STATUS):
        try:
            status = json.load(open(STATUS, encoding="utf-8")).get("seetal-gpu-v2", "UNKNOWN")
        except Exception:
            status = "UNKNOWN"

    print(f"status={status} attempts_today={attempts}/{MAX_PER_DAY}")
    if not should_heal(status, attempts):
        print("heal nahi chahiye")
        return 0
    if dry:
        print("DRY: push karta")
        return 0

    r = subprocess.run(["kaggle", "kernels", "push", "-p", KERNEL_DIR],
                       capture_output=True, text=True)
    print((r.stdout or "")[-300:])
    print((r.stderr or "")[-200:])
    state[today] = attempts + 1
    os.makedirs(os.path.dirname(HEAL), exist_ok=True)
    json.dump(state, open(HEAL, "w", encoding="utf-8"))
    print("heal attempt:", attempts + 1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
