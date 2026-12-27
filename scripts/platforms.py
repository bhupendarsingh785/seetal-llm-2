#!/usr/bin/env python3
"""platforms.py — SEETAL ka platform capability registry (ek jagah sab ka status).

    python3 scripts/platforms.py            # sab platforms ka status
    python3 scripts/platforms.py github     # ek platform ki detail
    python3 scripts/platforms.py --json

Design (adapter pattern):
  har platform ek entry hai: name, kya deta hai (capability), kaise juda hai
  (connect), status kaise check hota hai (check), aur agla kadam (next).
  Naya platform jodna = PLATFORMS me ek entry add karna.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run(cmd, timeout=20):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or r.stderr).strip()
    except Exception as e:
        return 1, str(e)


def _gh_auth():
    if not shutil.which("gh"):
        return "gh CLI nahi hai"
    rc, out = _run(["gh", "auth", "status"])
    return "connected" if rc == 0 else "not connected"


def _verified(name, max_days=7):
    """reports/platform-verified.json se last verified date; purani ho to 'stale'."""
    import json as _j
    from datetime import date as _d
    p = os.path.join(ROOT, "reports", "platform-verified.json")
    if not os.path.exists(p):
        return None, "never verified"
    try:
        v = _j.load(open(p, encoding="utf-8")).get(name)
        if not v:
            return None, "never verified"
        age = (_d.today() - _d.fromisoformat(v["verified_at"])).days
        if age > max_days:
            return False, f"stale ({age} din purani verification, {v['verified_at']})"
        return True, f"verified {v['verified_at']}"
    except Exception as e:
        return None, str(e)[:40]


def _file(rel):
    return os.path.exists(os.path.join(ROOT, rel))


PLATFORMS = {
    "github": {
        "capability": "code + data repo, Actions (2000 min/month CPU), Pages",
        "connect": "gh CLI (App) — repo bhupendarsingh785/seetal-llm-2",
        "check": _gh_auth,
        "next": "—",
    },
    "cloudflare": {
        "capability": "Worker /chat (Workers AI), Pages seetal-device, D1, KV",
        "connect": "Cloudflare MCP execute (account ke andar)",
        "check": lambda: (lambda ok, msg: ("configured (MCP) — " + msg) if ok else msg)(*_verified("cloudflare")),
        "next": "—",
    },
    "supabase": {
        "capability": "edge function probe (Worker ko call karne ke liye)",
        "connect": "Supabase MCP (project seetal-trader)",
        "check": lambda: (lambda ok, msg: ("configured (MCP) — " + msg) if ok else msg)(*_verified("supabase")),
        "next": "—",
    },
    "lightning-ai": {
        "capability": "GPU T4/L4/A100 40GB tak (free credits), CPU studio",
        "connect": "signup + phone; free credits (card optional)",
        "check": lambda: "not signed up",
        "next": "lightning.ai -> signup -> free credits",
    },
    "github-actions": {
        "capability": "CPU CI — 2000 min/month free (night rotation + voice health)",
        "connect": "GitHub account (already connected via gh)",
        "check": _gh_auth,
        "next": "—",
    },
    "oracle-cloud": {
        "capability": "Always Free: 2 OCPU / 12 GB ARM, 200 GB disk (24x7 CPU)",
        "connect": "Oracle Cloud signup + card verification",
        "check": lambda: "not signed up",
        "next": "cloud.oracle.com -> Always Free -> ARM VM",
    },
    "modal": {
        "capability": "GPU T4-H100, $30/month compute credit",
        "connect": "signup + card",
        "check": lambda: "not signed up",
        "next": "modal.com -> starter plan",
    },
    "colab": {
        "capability": "GPU T4 16 GB (free) — VAANI fine-tune",
        "connect": "user ka Google login (browser) — notebook repo me hai",
        "check": lambda: "notebook ready" if _file("notebooks/vaani-kokoro-colab.ipynb") else "missing",
        "next": "user: notebook kholo -> T4 -> Run all",
    },
    "kaggle": {
        "capability": "2x T4 16 GB, ~30 GPU h/week",
        "connect": "KAGGLE_API_TOKEN (GitHub secret)",
        "check": lambda: (lambda ok, msg: ("connected via Actions — " + msg) if ok else msg)(*_verified("kaggle")),
        "next": "VAANI kernel push karo (kaggle kernels push)",
    },
    "huggingface": {
        "capability": "models (Kokoro, Prakriti), ZeroGPU 5 min/din",
        "connect": "HF token (nahi hai)",
        "check": lambda: "no token" if not os.environ.get("HF_TOKEN") else "token set",
        "next": "token banao (read) -> HF_TOKEN",
    },
    "indiaai": {
        "capability": "subsidised GPU hours (IndiaAI Compute Portal, <5000 h auto-approve)",
        "connect": "DigiLocker/e-Pramaan login + APAAR ID (student)",
        "check": lambda: "not registered",
        "next": "apaar ID -> compute.indiaai.gov.in -> project proposal (1-25 tareekh)",
    },
    "nsm-param": {
        "capability": "C-DAC PARAM HPC (GPU Rs 42/card-hour academic, free limited)",
        "connect": "nsmindia.in user creation portal (institutional email)",
        "check": lambda: "not registered",
        "next": "institutional email + HOD/PI verification",
    },
}


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    as_json = "--json" in sys.argv

    if args and args[0] in PLATFORMS:
        p = PLATFORMS[args[0]]
        st = p["check"]()
        print(f"{args[0]}\n  capability: {p['capability']}\n  connect: {p['connect']}\n  status: {st}\n  next: {p['next']}")
        return 0

    out = {}
    for name, p in PLATFORMS.items():
        out[name] = {"capability": p["capability"], "status": p["check"](), "next": p["next"]}
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    print(f"{'platform':12} {'status':22} capability")
    for n, v in out.items():
        print(f"{n:12} {v['status']:22} {v['capability'][:60]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
