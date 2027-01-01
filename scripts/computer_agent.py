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

# research (GUI grounding 2026): risk classes — destructive par human gate
RISK = {"click": "reversible", "type": "reversible", "key": "reversible",
        "scroll": "reversible", "done": "none"}
DESTRUCTIVE_WORDS = ("delete", "send", "pay", "approve", "remove", "submit")


def parse_screen(text: str) -> list:
    """screen text se elements nikaalo: 'Button: Send' -> {role, name, disabled}."""
    els = []
    for line in (text or "").splitlines():
        line = line.strip()
        m = re.match(r"(?i)^(button|link|input|field|menu|checkbox)\s*[:\-]\s*(.+)$", line)
        if m:
            name = m.group(2).strip()
            low = name.lower()
            disabled = any(w in low for w in ("(disabled)", "[disabled]", "(off)", "disabled"))
            clean = re.sub(r"\s*[\[\(](disabled|off)[\]\)]", "", name, flags=re.I).strip()
            els.append({"role": m.group(1).lower(), "name": clean, "disabled": disabled})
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
    # 2) click karna hai? goal ke shabd element naam me (disabled ko chhodo = hard veto)
    for e in els:
        if e.get("disabled"):
            continue
        if any(w in e["name"].lower() for w in g.split() if len(w) > 2):
            act = "click"
            risky = any(w in e["name"].lower() for w in DESTRUCTIVE_WORDS)
            return {"action": act, "target": e["name"], "why": f"'{e['name']}' goal se match",
                    "risk": "destructive" if risky else RISK[act],
                    "needs_human_gate": bool(risky)}
    # 3) enter dabao
    if "enter" in g or "submit" in g:
        return {"action": "key", "key": "enter", "why": "submit maanga"}
    # 4) kuch nahi mila
    return {"action": "done", "why": "koi element match nahi — insan se poochho", "elements": [e["name"] for e in els]}


def verify_after(before: str, after: str, expect: str = "") -> str:
    """post-action verification (research: action-effect check).

    SUCCESS = screen badla (aur expect diya ho to wo bhi aaya), NO_CHANGE = wahi screen.
    """
    if (before or "").strip() == (after or "").strip():
        return "NO_CHANGE"
    if expect and expect.lower() not in (after or "").lower():
        return "NO_CHANGE"
    return "SUCCESS"


def retry_plan(goal: str, screen: str, fails: int = 0) -> dict:
    """2 fail ke baad strategy badlo (research: same click dobara mat karo)."""
    if fails >= 2:
        return {"action": "done", "why": "2 baar fail — strategy badlo (zoom/keyboard/accessibility) ya insan se poochho"}
    return plan(goal, screen)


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
