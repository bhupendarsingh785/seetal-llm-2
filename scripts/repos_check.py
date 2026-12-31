#!/usr/bin/env python3
"""repos_check.py — sab repositories ka hisaab (31 Dec 2026).

    python3 scripts/repos_check.py          # report + reports/repos-health.json
    python3 scripts/repos_check.py --json   # sirf json

Har repo: size, visibility, last push, latest workflow run (status/conclusion).
Koi repo chhoot na jaye — ye list har baar gh se aati hai (static nahi).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reports", "repos-health.json")
OWNER = "bhupendarsingh785"


def gh(args: list) -> str:
    r = subprocess.run(["gh"] + args, capture_output=True, text=True, timeout=60)
    return r.stdout if r.returncode == 0 else ""


def repos() -> list:
    out = gh(["repo", "list", OWNER, "--limit", "100", "--json",
              "name,visibility,pushedAt,description"])
    try:
        return json.loads(out or "[]")
    except Exception:
        return []


def last_run(name: str) -> dict:
    out = gh(["run", "list", "-R", f"{OWNER}/{name}", "--limit", "1", "--json",
              "workflowName,status,conclusion,createdAt"])
    try:
        d = json.loads(out or "[]")
        return d[0] if d else {}
    except Exception:
        return {}


def main() -> int:
    rs = repos()
    rows = []
    for r in sorted(rs, key=lambda x: -(x.get("size") or 0)):
        n = r["name"]
        lr = last_run(n)
        sz = gh(["api", f"repos/{OWNER}/{n}", "--jq", ".size"]).strip()
        rows.append({"name": n, "visibility": r.get("visibility"),
                     "size_kb": int(sz) if sz.isdigit() else 0,
                     "pushed": (r.get("pushedAt") or "")[:10],
                     "last_workflow": lr.get("workflowName", "-"),
                     "last_status": lr.get("conclusion") or lr.get("status") or "-"})
    rep = {"when": __import__("datetime").datetime.utcnow().isoformat(timespec="seconds") + "Z",
           "count": len(rows), "total_mb": round(sum(r["size_kb"] or 0 for r in rows) / 1024),
           "repos": rows}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(rep, open(OUT, "w", encoding="utf-8"), indent=1)
    if "--json" in sys.argv:
        print(json.dumps(rep, ensure_ascii=False))
        return 0
    print(f"repos: {rep['count']} | total {rep['total_mb']} MB")
    for r in rows:
        print(f"{r['name'][:38]:38} {r['size_kb'] or 0:>8} KB  {r['visibility'][:6]:6}  {r['last_status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
