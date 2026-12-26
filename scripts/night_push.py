#!/usr/bin/env python3
"""night_push.py — night ka result commit + push, conflict-proof.

Problem: do night runs overlap ho jaate hain (schedule + tick). Dono purana state
padhte hain, dono commit karte hain -> rebase conflict (night-log.json, wiki-extra.txt).

Fix: pehle normal commit + rebase + push. Conflict aaye to:
  1. apni files temp me bachao
  2. git reset --hard origin/main
  3. union-merge: night-log entries (by 'when'), night-state index = max,
     data-collected/*.txt lines (by pehle 80 chars)
  4. commit + push
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATHS = ["reports/night-log.json", "reports/night-state.json", "data-collected"]


def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    print(f"$ {' '.join(cmd)} -> {r.returncode}")
    if out.strip():
        print(out.strip()[-1500:])
    return r.returncode


def _read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def union_txt(local, remote):
    seen, out = set(), []
    for src in (remote, local):
        for line in src.splitlines():
            k = line.strip()[:80]
            if line.strip() and k not in seen:
                seen.add(k)
                out.append(line)
    return "\n".join(out) + "\n"


def union_log(local, remote):
    try:
        a = json.loads(remote) if remote.strip() else []
        b = json.loads(local) if local.strip() else []
    except Exception:
        return local
    seen = {e.get("when") for e in a}
    for e in b:
        if e.get("when") not in seen:
            a.append(e)
            seen.add(e.get("when"))
    a.sort(key=lambda e: e.get("when") or "")
    return json.dumps(a, indent=1)


def union_state(local, remote):
    try:
        a = json.loads(remote) if remote.strip() else {"index": 0}
        b = json.loads(local) if local.strip() else {"index": 0}
    except Exception:
        return local
    a["index"] = max(int(a.get("index", 0)), int(b.get("index", 0)))
    return json.dumps(a, indent=1)


def main() -> int:
    msg = f"night: round {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}"
    run(["git", "add", "-A", "reports", "data-collected"])
    run(["git", "commit", "-m", msg])          # no change -> ignore

    if run(["git", "pull", "--rebase", "-q", "origin", "main"]) == 0:
        return run(["git", "push"])

    # ---- conflict path ----
    run(["git", "rebase", "--abort"])
    # shallow clone me origin/main stale ho sakta hai -> merge se pehle explicit fetch
    run(["git", "fetch", "origin", "main", "-q"])
    tmp = tempfile.mkdtemp()
    for p in ["reports/night-log.json", "reports/night-state.json"] + \
             glob.glob("data-collected/*.txt"):
        if os.path.exists(os.path.join(ROOT, p)):
            shutil.copy(os.path.join(ROOT, p), os.path.join(tmp, os.path.basename(p)))
    run(["git", "reset", "--hard", "origin/main"])

    # merge
    lg = os.path.join(ROOT, "reports/night-log.json")
    open(lg, "w", encoding="utf-8").write(union_log(_read(os.path.join(tmp, "night-log.json")), _read(lg)))
    st = os.path.join(ROOT, "reports/night-state.json")
    open(st, "w", encoding="utf-8").write(union_state(_read(os.path.join(tmp, "night-state.json")), _read(st)))
    for f in glob.glob(os.path.join(tmp, "*.txt")):
        dst = os.path.join(ROOT, "data-collected", os.path.basename(f))
        open(dst, "w", encoding="utf-8").write(union_txt(_read(f), _read(dst)))
    print("conflict resolve: union merge done")

    run(["git", "add", "-A", "reports", "data-collected"])
    run(["git", "commit", "-m", msg + " (union merge)"])
    run(["git", "pull", "--rebase", "-q", "origin", "main"])
    return run(["git", "push"])


if __name__ == "__main__":
    raise SystemExit(main())
