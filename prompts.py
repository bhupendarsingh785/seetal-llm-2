#!/usr/bin/env python3
"""prompts.py — prompt files (prompts/*.md) loader.

Format: frontmatter (name, version, changelog) + body with {{placeholders}}.

    from prompts import load, render, list_prompts
    load("system") -> {"name","version","text"}
    render("planner", goal="x", last_step="y", state="z")

CLI: python3 prompts.py list | show system
"""
from __future__ import annotations

import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(ROOT, "prompts")
_FM = re.compile(r"^---\n(.*?)\n---\n?", re.S)
_PH = re.compile(r"\{\{\s*(\w+)\s*\}\}")


class PromptError(ValueError):
    pass


def list_prompts() -> list:
    if not os.path.isdir(DIR):
        return []
    return sorted(f[:-3] for f in os.listdir(DIR) if f.endswith(".md"))


def load(name: str) -> dict:
    p = os.path.join(DIR, name + ".md")
    if not os.path.isfile(p):
        raise PromptError(f"prompt nahi mila: {name}")
    raw = open(p, encoding="utf-8").read()
    m = _FM.match(raw)
    meta = {}
    text = raw
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = raw[m.end():].strip()
    return {"name": meta.get("name", name), "version": meta.get("version", "?"),
            "changelog": meta.get("changelog", ""), "text": text}


def render(name: str, **kw) -> str:
    """{{placeholder}} bharo — koi placeholder chhota ho to error (guess nahi)."""
    d = load(name)
    missing = [k for k in set(_PH.findall(d["text"])) if k not in kw]
    if missing:
        raise PromptError(f"{name}: placeholder missing: {sorted(missing)}")
    return _PH.sub(lambda m: str(kw[m.group(1)]), d["text"])


EFFORTS = ("low", "medium", "high", "xhigh")
_EFFORT_TEXT = {
    "low": "Jaldi jawab do — chhoti soch, seedha result.",
    "medium": "Thoda socho — 1-2 step verify karke jawab do.",
    "high": "Dhyan se socho — plan, phir step-by-step, phir verify.",
    "xhigh": "Sabse gehri soch — assumptions likho, alternative dekho, evidence ke saath jawab do.",
}


def effort_block(level: str = "high") -> str:
    """Muse Glimmer 1.5 se liya pattern: reasoning effort levels (low/medium/high/xhigh)."""
    if level not in EFFORTS:
        raise PromptError(f"effort galat: {level} — {EFFORTS} me se ek")
    return f"[reasoning_effort={level}] {_EFFORT_TEXT[level]}"


def main(argv=None) -> int:
    import sys
    a = list(sys.argv[1:] if argv is None else argv)
    if a and a[0] == "show" and len(a) > 1:
        d = load(a[1])
        print(f"[{d['name']} v{d['version']}] {d['changelog']}")
        print(d["text"])
        return 0
    for n in list_prompts():
        d = load(n)
        print(f"{n:12s} v{d['version']}  {len(d['text'])} chars")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
