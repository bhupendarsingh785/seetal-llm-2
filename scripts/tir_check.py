#!/usr/bin/env python3
"""tir_check.py — E2E TIR account check (bina kuch launch kiye).

    TIR_API_KEY=... TIR_API_TOKEN=... python3 scripts/tir_check.py

Kya karta hai: GPU plans & pricing list (Delhi + Chennai) maangta hai,
account/credits dikhta hai to print karta hai. Kuch launch/delete nahi karta.
"""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request

BASE = "https://api.e2enetworks.com/myaccount/api/v1/gpu"   # docs: base URL
ALT = "https://api.e2enetworks.com/myaccount/publicapi/v1"   # purana path


def call(path: str, params: dict, base: str | None = None) -> tuple:
    key = os.environ.get("TIR_API_KEY", "")
    tok = os.environ.get("TIR_API_TOKEN", "")
    if not key or not tok:
        return 0, {"error": "TIR_API_KEY / TIR_API_TOKEN missing"}
    q = urllib.parse.urlencode({**params, "apikey": key})
    req = urllib.request.Request(f"{(base or BASE)}/{path}?{q}",
                                 headers={"Authorization": f"Bearer {tok}",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, json.loads(r.read().decode("utf-8", "ignore"))
    except Exception as e:
        code = getattr(e, "code", 0)
        body = ""
        try:
            body = e.read().decode("utf-8", "ignore")[:300]
        except Exception:
            pass
        return code, {"error": str(e)[:200], "body": body}


def main() -> int:
    # dono base try karo (docs ka naya base pehle)
    for base in (BASE, ALT):
        for loc in ("Delhi", "Chennai"):
            st, data = call("plans-and-pricing/list/", {"service": "container", "location": loc,
                                                        "currency": "INR"}, base=base)
            print(f"== {base.split('/myaccount/')[1]} {loc}: HTTP {st}")
        if isinstance(data, dict) and "error" in data:
            print("  ", data["error"], data.get("body", "")[:200])
            continue
        plans = data if isinstance(data, list) else data.get("plans") or data.get("data") or []
        print("   plans:", len(plans) if hasattr(plans, "__len__") else "?")
        try:
            for p in (plans[:6] if isinstance(plans, list) else []):
                nm = p.get("plan_name") or p.get("name") or p.get("gpu") or str(p)[:60]
                pr = p.get("price") or p.get("hourly_cost") or p.get("price_per_hour") or "?"
                print("   -", nm, "| ₹", pr)
        except Exception as e:
            print("   parse:", str(e)[:80], str(data)[:200])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# recheck 2 Jan 2027

# recheck after token re-paste

# recheck after support call

# recheck after E2E setup

# recheck after token recreate
