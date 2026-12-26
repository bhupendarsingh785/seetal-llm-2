#!/usr/bin/env python3
"""night_skills.py — raat me GitHub se skill repos khod kar training data banao.

Har run: top skill repos (stars) me se ek repo uthata hai (rotate state),
uske SKILL.md files padhta hai, aur data-collected/github-skills.txt me jodta hai.

    python3 scripts/night_skills.py            # ek repo
    python3 scripts/night_skills.py --repos 2  # do repo
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data-collected", "github-skills.txt")
STATE = os.path.join(ROOT, "reports", "skills-rotate.json")
SEEN = os.path.join(ROOT, "reports", "github-skills-seen.json")
SEARCH_Q = "claude+skills+in:name,description"
MAX_FILES = 20
MAX_CHARS = 2500


def gh(path: str) -> str:
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"gh api fail: {path}: {r.stderr[:200]}")
    return r.stdout


def search_repos() -> list[str]:
    out = gh(f"search/repositories?q={SEARCH_Q}&sort=stars&per_page=25")
    d = json.loads(out)
    return [it["full_name"] for it in d.get("items", []) if it["full_name"] != "affaan-m/ECC"]  # ECC alag se hai


def skill_paths(repo: str) -> list[str]:
    out = gh(f"repos/{repo}/git/trees/HEAD?recursive=1")
    d = json.loads(out)
    return [t["path"] for t in d.get("tree", [])
            if t["path"].endswith("SKILL.md") and t.get("type") == "blob"][:MAX_FILES]


def fetch_text(repo: str, path: str) -> str:
    out = gh(f"repos/{repo}/contents/{path}")
    d = json.loads(out)
    return base64.b64decode(d.get("content", "")).decode("utf-8", errors="ignore")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos", type=int, default=1)
    a = ap.parse_args(argv)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    state = json.load(open(STATE)) if os.path.exists(STATE) else {"index": 0, "repos": []}
    if not state.get("repos"):
        state["repos"] = search_repos()
        state["index"] = 0
        print("repos:", len(state["repos"]))
    seen = set(json.load(open(SEEN))) if os.path.exists(SEEN) else set()

    added = 0
    for _ in range(a.repos):
        repo = state["repos"][state["index"] % len(state["repos"])]
        try:
            paths = skill_paths(repo)
        except Exception as e:
            print("skip", repo, str(e)[:80]); paths = []
        for p in paths:
            try:
                txt = fetch_text(repo, p)
            except Exception:
                continue
            h = hashlib.sha1(txt[:4000].encode()).hexdigest()
            if h in seen:
                continue
            seen.add(h)
            body = txt[:MAX_CHARS]
            with open(OUT, "a", encoding="utf-8") as f:
                f.write(f"\n\n### repo: {repo} :: {p}\n{body}\n")
            added += 1
        state["index"] = (state["index"] + 1) % len(state["repos"])
        print(f"repo {repo}: {len(paths)} SKILL.md")
    json.dump(state, open(STATE, "w"), indent=1)
    json.dump(sorted(seen), open(SEEN, "w"))
    print("added:", added, "total chars:", os.path.getsize(OUT) if os.path.exists(OUT) else 0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
