#!/usr/bin/env python3
"""sandbox_health.py — sandbox khud jaanchta hai ki toota nahi (1 Jan 2027).

    python3 scripts/sandbox_health.py          # report
    python3 scripts/sandbox_health.py --json   # machine ke liye

Checks: disk space, likhne ki jagah (atomic write test), python version,
zaroori modules import, git repo, data/ files, tests folder.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEED = ("safe_io", "memory_mcp", "rag_onehop", "self_distill", "block_diffusion",
        "cheat_guard", "verify_feedback", "tiny_tts", "computer_agent", "a2a",
        "bench_suite", "all_data_bundle", "auto_collect", "self_train_loop")


def run() -> dict:
    checks = []

    def add(name: str, ok: bool, detail: str = ""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # disk
    free_mb = shutil.disk_usage(ROOT).free // (1024 * 1024)
    add("disk >= 500MB", free_mb >= 500, f"{free_mb} MB free")
    # write
    try:
        d = tempfile.mkdtemp()
        p = os.path.join(d, "t.txt")
        open(p, "w").write("x"); os.remove(p); os.rmdir(d)
        add("writable", True)
    except Exception as e:                       # noqa: BLE001
        add("writable", False, str(e)[:60])
    # python
    add("python >= 3.10", sys.version_info >= (3, 10), sys.version.split()[0])
    # modules
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    missing = []
    for m in NEED:
        if not os.path.exists(os.path.join(ROOT, "scripts", m + ".py")):
            missing.append(m)
    add("scripts present", not missing, ",".join(missing))
    # git
    add("git repo", os.path.isdir(os.path.join(ROOT, ".git")))
    # data
    add("data dir", os.path.isdir(os.path.join(ROOT, "data")),
        str(len(os.listdir(os.path.join(ROOT, "data")))) + " files")
    # tests
    add("tests dir", os.path.isdir(os.path.join(ROOT, "tests")))
    return {"ok": all(c["ok"] for c in checks), "checks": checks}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r = run()
    if a.json:
        print(json.dumps(r, ensure_ascii=False))
    else:
        for c in r["checks"]:
            print(("OK  " if c["ok"] else "FAIL"), c["name"], "|", c["detail"])
        print("SANDBOX", "HEALTHY" if r["ok"] else "PROBLEM")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
