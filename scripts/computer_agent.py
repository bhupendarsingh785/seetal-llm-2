#!/usr/bin/env python3
"""computer_agent.py — computer-use agent (rule-based core, 1 Jan 2027).

Research: SkyCUA (27B) real-time computer-use agent — screen dekh kar action.
Hamara core: screen state (text + elements) -> action (click/type/key).
Model hook pluggable; default rules.

    python3 scripts/computer_agent.py --demo
"""
from __future__ import annotations

import argparse
import re

ACTIONS = ("click", "type", "key", "scroll", "done")


def parse_screen(text: str) -> list:
    """screen text se elements nikaalo: 'Button: Send' -> {role, name}."""
    els = []
    for line in (text or "").splitlines():
        line = line.strip()
        m = re.match(r"(?i)^(button|link|input|field|menu|checkbox)\s*[:\-]\s*(.+)$", line)
        if m:
            els.append({"role": m.group(1).lower(), "name": m.group(2).strip()})
    return els


def plan(goal: str, screen: str) -> dict:
    """goal + screen -> ek action. (rule-based; model hook pluggable)"""
    els = parse_screen(screen)
    g = (goal or "").lower()
    # 1) type karna hai?
    m = re.search(r"type\s+[\"']?(.+?)[\"']?(?:\s+(?:in|into)\s+|$)", g)
    if m and any(e["role"] in ("input", "field") for e in els):
        f = next(e for e in els if e["role"] in ("input", "field"))
        return {"action": "type", "target": f["name"], "text": m.group(1).strip(), "why": "input field mila"}
    # 2) click karna hai? goal ke shabd element naam me
    for e in els:
        if any(w in e["name"].lower() for w in g.split() if len(w) > 2):
            return {"action": "click", "target": e["name"], "why": f"'{e['name']}' goal se match"}
    # 3) enter dabao
    if "enter" in g or "submit" in g:
        return {"action": "key", "key": "enter", "why": "submit maanga"}
    # 4) kuch nahi mila
    return {"action": "done", "why": "koi element match nahi — insan se poochho", "elements": [e["name"] for e in els]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        screen = "Button: Send\nInput: Search\nLink: Settings"
        print(plan("type hello in search", screen))
        print(plan("click send", screen))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
