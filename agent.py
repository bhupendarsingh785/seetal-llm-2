#!/usr/bin/env python3
"""agent.py — SEETAL ka EK agent (night training + Kaggle, dono ek jagah).

Commands:
  python3 agent.py night-step            agla dataset chuno, train karo, log likho
  python3 agent.py night-collect         wiki se naya data lao (quality filter)
  python3 agent.py night                 night-step + night-collect
  python3 agent.py kaggle status|quota|push
  python3 agent.py status                dono ka haal ek jagah

Purane modules wahin hain (scripts/night_step.py, scripts/night_collect.py,
kaggle/agent.py) — ye unko load karke ek entry point deta hai.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def _load(rel: str):
    path = os.path.join(ROOT, rel)
    name = os.path.basename(rel).replace(".py", "")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cmd_night_step() -> int:
    return _load("scripts/night_step.py").main()


def cmd_night_collect() -> int:
    return _load("scripts/night_collect.py").main()


def cmd_night() -> int:
    rc = cmd_night_step()
    if rc != 0:
        print("night-step fail:", rc)
        return rc
    return cmd_night_collect()


def cmd_kaggle(task: str) -> int:
    return _load("kaggle/agent.py").main(task)


def cmd_status() -> int:
    """Dono agents ka haal ek jagah."""
    out = {}
    # night
    st = os.path.join(ROOT, "reports", "night-state.json")
    lg = os.path.join(ROOT, "reports", "night-log.json")
    if os.path.exists(st):
        out["night_state"] = json.load(open(st, encoding="utf-8"))
    if os.path.exists(lg):
        log = json.load(open(lg, encoding="utf-8"))
        out["night_rounds"] = len(log)
        if log:
            out["night_last"] = log[-1]
    # kaggle
    kl = os.path.join(ROOT, "reports", "kaggle-agent-log.json")
    if os.path.exists(kl):
        klog = json.load(open(kl, encoding="utf-8"))
        if klog:
            out["kaggle_last"] = klog[-1]
    print(json.dumps(out, indent=1))
    return 0


def cmd_ask(question: str) -> int:
    """Ek jagah se jawab: knowledge search + ModelGateway (local-first)."""
    if not question:
        print('sawal do: python3 agent.py ask "..."')
        return 2
    ctx = ""
    try:
        from knowledge import KnowledgeIndex
        idx = KnowledgeIndex.load()
        hits = idx.search(question, k=3)
        if hits:
            ctx = "\n".join(h.get("text", "") for h in hits)[:800]
    except Exception:
        pass
    prompt = question if not ctx else f"सन्दर्भ:\n{ctx}\n\nप्रश्न: {question}\nउत्तर:"
    from model_gateway import ModelGateway
    gw = ModelGateway()
    try:
        out = gw.complete(prompt, max_tokens=128)
    except Exception as e:
        print("jawab nahi mila:", e)
        return 1
    print(out.get("text", ""))
    print(f"\n[provider: {out.get('provider')}]")
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "night-step":
        return cmd_night_step()
    if cmd == "night-collect":
        return cmd_night_collect()
    if cmd == "night":
        return cmd_night()
    if cmd == "kaggle":
        return cmd_kaggle(rest[0] if rest else None)
    if cmd == "status":
        return cmd_status()
    if cmd == "ask":
        return cmd_ask(" ".join(rest))
    print(f"unknown command: {cmd}")
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
