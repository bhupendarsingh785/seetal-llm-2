#!/usr/bin/env python3
"""continuous_monitor.py — khud monitoring (2 Jan 2027).

Limitation #1 ("sirf message par chalti hoon") hatane ke liye:
ye script schedule par chalta hai (night workflow + cron), system ki
asli halat jaanchta hai aur data/monitor-state.json me likhta hai.

    python3 scripts/continuous_monitor.py            # ek check
    python3 scripts/continuous_monitor.py --json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "monitor-state.json")


def _load(name):
    p = os.path.join(ROOT, "scripts", name + ".py")
    if not os.path.exists(p):
        return None
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def check() -> dict:
    out = {"when": int(time.time()), "checks": {}}
    sh = _load("sandbox_health")
    if sh:
        try:
            r = sh.run()
            out["checks"]["sandbox"] = r["ok"]
        except Exception as e:
            out["checks"]["sandbox"] = False
            out["sandbox_error"] = str(e)[:80]
    sf = _load("silent_fail_check")
    if sf:
        try:
            r = sf.check()
            out["checks"]["silent_fail"] = r["ok"]
            out["high"] = r.get("high", 0)
        except Exception:
            out["checks"]["silent_fail"] = False
    sm = _load("self_model")
    if sm:
        try:
            m = sm.build()
            out["scripts"] = m["architecture"]["scripts"]
            out["tasks"] = m["current_state"].get("tasks")
        except Exception:
            pass
    out["ok"] = all(out["checks"].values()) if out["checks"] else False
    return out


def save(r: dict) -> None:
    prev = []
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT, encoding="utf-8")).get("history", [])
        except Exception:
            prev = []
    prev.append({"when": r["when"], "ok": r["ok"], "checks": r["checks"]})
    prev = prev[-50:]                      # aakhri 50 runs
    json.dump({"last": r, "history": prev}, open(OUT, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r = check()
    save(r)
    if a.json:
        print(json.dumps(r, ensure_ascii=False))
    else:
        print("MONITOR", "OK" if r["ok"] else "PROBLEM", "|", r["checks"])
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
