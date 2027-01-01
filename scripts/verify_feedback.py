#!/usr/bin/env python3
"""verify_feedback.py — answer ko verify karo aur STRUCTURED FEEDBACK do (1 Jan 2027).

Research (SoK: Agentic RAG 2026): verification module factual inconsistency ya
syntax error pakde to **structured feedback** deta hai (kya galat, kahan, kaise theek).

    python3 scripts/verify_feedback.py "hook 2 second me aata hai" --ctx "hook pehle 2 second me aata hai"
    from verify_feedback import verify
    r = verify(answer, context)  -> {"ok": bool, "issues": [...], "feedback": "..."}
"""
from __future__ import annotations

import argparse
import re


def _tok(s: str) -> set:
    return {w for w in re.findall(r"[\w\u0900-\u097F]+", (s or "").lower()) if len(w) > 2}


def _nums(s: str) -> set:
    return set(re.findall(r"\d+(?:\.\d+)?", s or ""))


def verify(answer: str, context: list | str | None = None, min_overlap: float = 0.3) -> dict:
    """answer ko context ke against jaancho.

    Checks:
      1. khaali answer
      2. context me na hone wale numbers (fact mismatch ka signal)
      3. context se overlap (min_overlap se kam -> grounded nahi)
      4. bahut lamba answer bina context
    """
    a = (answer or "").strip()
    issues = []
    if not a:
        return {"ok": False, "issues": ["khali answer"], "feedback": "jawab likho"}
    ctx = context if isinstance(context, list) else ([context] if context else [])
    ctx_txt = " ".join(str(c) for c in ctx)
    if ctx_txt:
        # 2) numbers
        bad_nums = sorted(n for n in _nums(a) if n not in ctx_txt)
        if bad_nums:
            issues.append(f"context me nahi mile numbers: {', '.join(bad_nums[:5])}")
        # 3) overlap
        ct = _tok(ctx_txt)
        at = _tok(a)
        ov = len(ct & at) / max(1, len(at))
        if ov < min_overlap:
            issues.append(f"context se overlap kam ({ov:.2f} < {min_overlap})")
    else:
        if len(a) > 300:
            issues.append("context nahi diya aur jawab lamba hai")
    ok = not issues
    fb = "theek hai — context se match" if ok else "galat: " + " | ".join(issues) + \
         " → context ke hisaab se dobara likho"
    return {"ok": ok, "issues": issues, "feedback": fb}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("answer")
    ap.add_argument("--ctx", default="")
    a = ap.parse_args(argv)
    r = verify(a.answer, a.ctx)
    print("OK" if r["ok"] else "FAIL", "|", r["feedback"])
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
