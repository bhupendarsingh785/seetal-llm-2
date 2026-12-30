#!/usr/bin/env python3
"""tasks.py — task ledger (kya karna hai / kya ho gaya). Kabhi bhoolna nahi.

    python3 scripts/tasks.py list [--open]
    python3 scripts/tasks.py add "task" [--note "..."]
    python3 scripts/tasks.py done <id> [--note "..."]
File: docs/TASKS.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "docs", "TASKS.json")


def load() -> dict:
    if os.path.exists(PATH):
        return json.load(open(PATH, encoding="utf-8"))
    return {"tasks": [], "next_id": 1}


def save(d: dict) -> None:
    json.dump(d, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    render_md(d)


def render_md(d: dict) -> None:
    """docs/TASKS.md — insaan ke padhne wala view (JSON ke saath sync)."""
    md = os.path.join(ROOT, "docs", "TASKS.md")
    lines = ["# SEETAL TASKS (auto — `scripts/tasks.py` se banta hai)", ""]
    done = [t for t in d["tasks"] if t.get("status") == "done"]
    op = [t for t in d["tasks"] if t.get("status") != "done"]
    lines.append(f"**{len(op)} open / {len(d['tasks'])} total**")
    lines.append("")
    lines.append("## Open")
    for t in op:
        lines.append(f"- [ ] #{t['id']} {t['title']}" + (f" — {t['note']}" if t.get("note") else ""))
    lines.append("")
    lines.append("## Done")
    for t in done:
        lines.append(f"- [x] #{t['id']} {t['title']}" + (f" — {t['note']}" if t.get("note") else ""))
    open(md, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def add(title: str, note: str = "", status: str = "open") -> dict:
    d = load()
    t = {"id": d["next_id"], "title": title, "status": status, "note": note,
         "added": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    d["tasks"].append(t)
    d["next_id"] += 1
    save(d)
    return t


def set_status(tid: int, status: str, note: str = "") -> dict | None:
    d = load()
    for t in d["tasks"]:
        if t["id"] == tid:
            t["status"] = status
            if note:
                t["note"] = note
            t["done_at"] = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
            save(d)
            return t
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    l = sub.add_parser("list")
    l.add_argument("--open", action="store_true")
    a = sub.add_parser("add")
    a.add_argument("title")
    a.add_argument("--note", default="")
    dn = sub.add_parser("done")
    dn.add_argument("id", type=int)
    dn.add_argument("--note", default="")
    args = ap.parse_args(argv)
    if args.cmd == "add":
        t = add(args.title, args.note)
        print(f"#{t['id']} added: {t['title']}")
        return 0
    if args.cmd == "done":
        t = set_status(args.id, "done", args.note)
        print(f"#{t['id']} done: {t['title']}" if t else "id nahi mila")
        return 0 if t else 1
    d = load()
    ts = d["tasks"]
    if getattr(args, "open", False):
        ts = [t for t in ts if t["status"] != "done"]
    for t in ts:
        mark = "x" if t["status"] == "done" else " "
        print(f"[{mark}] #{t['id']} {t['title']}" + (f" — {t['note']}" if t.get("note") else ""))
    print(f"\n{sum(1 for t in d['tasks'] if t['status'] != 'done')} open / {len(d['tasks'])} total")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
