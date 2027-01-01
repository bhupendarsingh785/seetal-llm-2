#!/usr/bin/env python3
"""a2a.py — agent-to-agent (A2A) messaging (1 Jan 2027).

Research: A2A = agents ek doosre ko kaam de sakein (capability negotiation +
message log). Yahan file-based, stdlib only.

    python3 scripts/a2a.py register agent_a "video script likhna"
    python3 scripts/a2a.py send agent_a agent_b "hook likho"
    python3 scripts/a2a.py inbox agent_b
    python3 scripts/a2a.py agents
"""
from __future__ import annotations

import argparse
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data", "a2a")
AGENTS = os.path.join(D, "agents.jsonl")
MSGS = os.path.join(D, "messages.jsonl")


def _add(path: str, row: dict) -> dict:
    os.makedirs(D, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def register(agent: str, capability: str) -> dict:
    return _add(AGENTS, {"agent": agent, "capability": capability, "ts": int(time.time())})


def agents() -> list:
    if not os.path.exists(AGENTS):
        return []
    return [json.loads(l) for l in open(AGENTS, encoding="utf-8") if l.strip()]


def send(src: str, dst: str, text: str) -> dict:
    return _add(MSGS, {"from": src, "to": dst, "text": text, "ts": int(time.time())})


def inbox(agent: str) -> list:
    if not os.path.exists(MSGS):
        return []
    return [json.loads(l) for l in open(MSGS, encoding="utf-8") if l.strip() and json.loads(l).get("to") == agent]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("register"); p1.add_argument("agent"); p1.add_argument("capability")
    p2 = sub.add_parser("send"); p2.add_argument("src"); p2.add_argument("dst"); p2.add_argument("text")
    p3 = sub.add_parser("inbox"); p3.add_argument("agent")
    sub.add_parser("agents")
    a = ap.parse_args(argv)
    if a.cmd == "register": print(register(a.agent, a.capability))
    elif a.cmd == "send": print(send(a.src, a.dst, a.text))
    elif a.cmd == "inbox": print(json.dumps(inbox(a.agent), ensure_ascii=False))
    else: print(json.dumps(agents(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
