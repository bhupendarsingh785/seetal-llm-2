#!/usr/bin/env python3
"""self_train_loop.py — khud se train hone ka loop (1 Jan 2027).

Kya karta hai (ek run me):
  1. auto-collect  -> naya data (web se) data/auto-collected.jsonl me
  2. all_data_bundle -> sab data ek bundle me
  3. self_distill  -> prompts par candidates + verify + best
  4. to_bundle     -> kept pairs text training bundle me
  5. report        -> reports/self-train-loop.json

    python3 scripts/self_train_loop.py            # ek round
    python3 scripts/self_train_loop.py --rounds 3
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
REPORT = os.path.join(ROOT, "reports", "self-train-loop.json")


def _run(script: str, *args) -> int:
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", script), *args],
                       capture_output=True, text=True, cwd=ROOT, timeout=600)
    print(f"[{script}] exit {r.returncode} | {(r.stdout or '').strip()[-160:]}")
    return r.returncode


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def round_once() -> dict:
    """ek step fail ho to bhi baaki chalte rahein (error record hota hai)."""
    out = {}
    try:
        out["auto_collect"] = _run("auto_collect.py")
    except Exception as e:                       # noqa: BLE001
        out["auto_collect"] = f"error: {str(e)[:80]}"
    try:
        out["all_data_bundle"] = _run("all_data_bundle.py")
    except Exception as e:                       # noqa: BLE001
        out["all_data_bundle"] = f"error: {str(e)[:80]}"
    try:
        sd = _load("self_distill")
        rows = sd.run(30)
        out["self_distill_kept"] = sum(1 for r in rows if r["kept"])
        sd.save(rows)
        out["bundle_lines_added"] = sd.to_bundle()
    except Exception as e:                       # noqa: BLE001
        out["self_distill_kept"] = f"error: {str(e)[:80]}"
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=1)
    a = ap.parse_args(argv)
    log = []
    for i in range(a.rounds):
        r = round_once()
        log.append(r)
        print("round", i + 1, r)
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    json.dump({"rounds": log}, open(REPORT, "w"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
