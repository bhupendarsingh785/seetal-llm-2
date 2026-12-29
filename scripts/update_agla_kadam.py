#!/usr/bin/env python3
"""update_agla_kadam.py — docs/AGLA-KADAM.md ka state/numbers block live data se bharo.

    python3 scripts/update_agla_kadam.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, "docs", "AGLA-KADAM.md")


def lines_of(rel: str) -> int:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return 0
    return sum(1 for l in open(p, encoding="utf-8") if l.strip())


def ledger_rows() -> int:
    p = os.path.join(ROOT, "reports", "evidence-ledger.jsonl")
    return sum(1 for l in open(p, encoding="utf-8") if l.strip()) if os.path.exists(p) else 0


def test_count() -> str:
    r = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q", "--collect-only"],
                       cwd=ROOT, capture_output=True, text=True)
    m = re.search(r"(\d+) tests? collected", r.stdout)
    return m.group(1) if m else "?"


def state_block() -> str:
    st = json.load(open(os.path.join(ROOT, "reports", "kaggle-status.json"), encoding="utf-8"))
    now = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    return (
        f"## Abhi ka state (auto — `scripts/update_agla_kadam.py`, {now})\n\n"
        f"- `seetal-gpu-v2` (text) → **{st.get('seetal-gpu-v2')}**\n"
        f"- `seetal-vaani-train` (VAANI) → **{st.get('seetal-vaani-train')}**\n"
        f"- kaggle-status checked_at: {st.get('checked_at')}\n"
        f"- CI → check `gh run list --workflow=ci.yml --limit 1`\n"
    )


def numbers_block() -> str:
    return (
        "## Numbers (auto)\n"
        f"- bundle: {lines_of('kaggle/data-dataset/train-bundle.txt')} lines\n"
        f"- SFT: {lines_of('data/hindi-sft.jsonl')} pairs · video-sft: {lines_of('data/video-sft.jsonl')}\n"
        f"- shabdawali: {lines_of('data/hindi-shabdawali.jsonl')}\n"
        f"- tests: {test_count()} · ledger: {ledger_rows()} rows\n"
    )


def main() -> int:
    s = open(DOC, encoding="utf-8").read()
    s = re.sub(r"<!-- STATE -->.*?<!-- /STATE -->",
               "<!-- STATE -->\n" + state_block() + "<!-- /STATE -->", s, flags=re.S)
    s = re.sub(r"<!-- NUMBERS -->.*?<!-- /NUMBERS -->",
               "<!-- NUMBERS -->\n" + numbers_block() + "<!-- /NUMBERS -->", s, flags=re.S)
    open(DOC, "w", encoding="utf-8").write(s)
    print("AGLA-KADAM.md updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
