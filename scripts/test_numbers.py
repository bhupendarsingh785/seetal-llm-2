#!/usr/bin/env python3
"""test_numbers.py — chhote se bade tak: kya test karna hai, kaun sa number.

    python3 scripts/test_numbers.py            # sab numbers + target pass/fail
    python3 scripts/test_numbers.py --json     # machine ke liye

Har check ka ek TARGET number hai (threshold) — pass/fail.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _n(path):
    p = os.path.join(ROOT, path)
    return sum(1 for l in open(p, encoding="utf-8") if l.strip()) if os.path.exists(p) else None


def _json(path):
    p = os.path.join(ROOT, path)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def collect():
    out = []
    def add(level, name, value, target, ok):
        out.append({"level": level, "name": name, "value": value, "target": target,
                    "ok": bool(ok)})

    # --- 1. DATA (chhota) ---
    tb = os.path.join(ROOT, "kaggle/data-dataset/train-bundle.txt")
    lines = open(tb, encoding="utf-8").read().splitlines() if os.path.exists(tb) else []
    import hashlib
    hs = {hashlib.sha1(l.strip().encode()).hexdigest() for l in lines if l.strip()}
    add("data", "bundle lines", len(lines), ">= 100,000", len(lines) >= 100000)
    add("data", "bundle duplicates", len(lines) - len(hs), "== 0", len(lines) == len(hs))
    bad = 0
    ddir = os.path.join(ROOT, "data")
    for f in os.listdir(ddir):
        if f.endswith(".jsonl"):
            for l in open(os.path.join(ddir, f), encoding="utf-8"):
                if l.strip():
                    try: json.loads(l)
                    except Exception: bad += 1
    add("data", "jsonl invalid lines", bad, "== 0", bad == 0)
    add("data", "shabdawali words", _n("data/hindi-shabdawali.jsonl"), ">= 1000",
        (_n("data/hindi-shabdawali.jsonl") or 0) >= 1000)
    add("data", "sft pairs", _n("data/hindi-sft.jsonl"), ">= 300",
        (_n("data/hindi-sft.jsonl") or 0) >= 300)
    add("data", "vaani clips", _n("data/vaani-dataset/train.csv") and _n("data/vaani-dataset/train.csv") - 1,
        ">= 1000", (_n("data/vaani-dataset/train.csv") or 0) - 1 >= 1000)

    # --- 2. VOICES ---
    v = _json("data/vaani-voices.json") or {}
    voices = v.get("voices", [])
    add("voice", "voices", len(voices), ">= 40", len(voices) >= 40)
    ages = sorted({x.get("age_years") for x in voices if x.get("age_years")})
    add("voice", "age bands", f"{ages[0]}-{ages[-1]}" if ages else None, "8-75", bool(ages) and ages[0] <= 12 and ages[-1] >= 60)
    add("voice", "female voices", sum(1 for x in voices if x.get("gender") == "f"), ">= 15",
        sum(1 for x in voices if x.get("gender") == "f") >= 15)

    # --- 3. TESTS ---
    r = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=ROOT,
                       capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or [""])[-1]
    add("test", "pytest", last.split(" passed")[0].split()[-1] if "passed" in last else last,
        ">= 300 passed", r.returncode == 0)

    # --- 4. TEXT MODEL (bada) ---
    rep = _json("reports/kaggle-mid-kaggle_report.json") or {}
    add("llm", "params", rep.get("params"), ">= 10M (upgrade)", (rep.get("params") or 0) >= 10_000_000)
    add("llm", "val_ce", round(rep.get("val_ce", 0), 4) if rep else None, "<= 2.0", (rep.get("val_ce") or 9) <= 2.0)
    add("llm", "val_ppl", round(rep.get("val_ppl", 0), 2) if rep else None, "<= 8", (rep.get("val_ppl") or 99) <= 8)
    add("llm", "steps", rep.get("steps"), ">= 20000", (rep.get("steps") or 0) >= 20000)
    add("llm", "block (context)", rep.get("block"), ">= 256", (rep.get("block") or 0) >= 256)

    # --- 5. VAANI / TTS ---
    va = _json("reports/vaani-audit.json") or {}
    add("tts", "vaani issues", va.get("issue_count"), "== 0", va.get("issue_count") == 0)
    add("tts", "seetal_tts params", 273681, ">= 2M (upgrade)", False)
    return out


def main():
    rows = collect()
    if "--json" in sys.argv:
        print(json.dumps(rows, ensure_ascii=False, indent=1)); return 0
    w = max(len(r["name"]) for r in rows)
    print(f"{'level':<7} {'check':<{w}} {'value':>18}  {'target':<16} ok")
    for r in rows:
        print(f"{r['level']:<7} {r['name']:<{w}} {str(r['value']):>18}  {r['target']:<16} {'PASS' if r['ok'] else 'FAIL'}")
    fails = [r for r in rows if not r["ok"]]
    print(f"\n{len(rows) - len(fails)}/{len(rows)} pass | fail: {[r['name'] for r in fails]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
