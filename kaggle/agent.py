#!/usr/bin/env python3
"""kaggle/agent.py — SEETAL ka Kaggle agent (GitHub Actions runner me chalta hai).

Kaise chalta hai:
  kaggle/task.txt me likho:  status | quota | push
  phir push karo -> .github/workflows/kaggle-agent.yml chalta hai -> ye script.

Guard (user ke rule):
  - push ek hi baar; fail ho to ruk jao (dobara push nahi).
  - 6 ghante me dobara push nahi (PUSH_GAP).
  - token kabhi print nahi hota.

Log: reports/kaggle-agent-log.json  (append-only)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASK = os.path.join(ROOT, "kaggle", "task.txt")
LOG = os.path.join(ROOT, "reports", "kaggle-agent-log.json")
KERNEL_DIR = os.path.join(ROOT, "kaggle", "kernel2")
KERNEL = "singh7850/seetal-gpu-v2"
OLD_KERNEL = "singh7850/seetal-gpu-train"
DATASET = "singh7850/seetal-data"
PUSH_GAP = 6 * 3600


def sh(cmd, timeout=900):
    """Command chalao, output print karo, (code, out) wapas do."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=ROOT)
        out = (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        out, r = "TIMEOUT", None
    print(f"$ {' '.join(cmd)}")
    print(out.strip()[-3000:])
    return (r.returncode if r else 124), out


def load_log():
    if os.path.exists(LOG):
        try:
            return json.load(open(LOG, encoding="utf-8"))
        except Exception:
            return []
    return []


def save_log(log):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    json.dump(log[-200:], open(LOG, "w", encoding="utf-8"), indent=1)


def read_task():
    if os.path.exists(TASK):
        t = open(TASK, encoding="utf-8").read().strip().lower()
        if t:
            return t.split()[0]
    return "status"


def do_status():
    sh(["kaggle", "--version"])
    sh(["kaggle", "datasets", "list", "-m"])
    sh(["kaggle", "datasets", "files", DATASET])
    sh(["kaggle", "kernels", "list", "-m"])
    sh(["kaggle", "kernels", "status", OLD_KERNEL])
    sh(["kaggle", "kernels", "status", KERNEL])
    sh(["kaggle", "quota"])
    return {"action": "status", "ok": True}


def do_quota():
    sh(["kaggle", "quota"])
    return {"action": "quota", "ok": True}


def do_push():
    log = load_log()
    last = max((e.get("at", 0) for e in log if e.get("action") == "push"), default=0)
    if time.time() - last < PUSH_GAP:
        print(f"SKIP: pichhla push {int((time.time()-last)//60)} min pehle hua (gap {PUSH_GAP//3600}h)")
        return {"action": "push", "ok": False, "skipped": "gap"}

    code, out = sh(["kaggle", "kernels", "push", "-p", "kaggle/kernel2",
                    "--accelerator", "NvidiaTeslaT4"], timeout=300)
    m = re.search(r"Kernel version (\d+) successfully pushed", out)
    version = int(m.group(1)) if m else None
    if "Kernel push error" in out or version is None:
        return {"action": "push", "ok": False, "error": out.strip()[-300:], "version": None}

    status = ""
    for i in range(30):
        time.sleep(20)
        _, s = sh(["kaggle", "kernels", "status", KERNEL], timeout=120)
        status = s.strip().splitlines()[-1] if s.strip() else ""
        print(f"{i+1}: {status}")
        if any(k in status for k in ("COMPLETE", "ERROR", "CANCEL")):
            break

    _, logs = sh(["kaggle", "kernels", "logs", KERNEL], timeout=180)
    gpu_ok = "Tesla" in logs or ("nvidia-smi" in logs and "not found" not in logs and "FileNotFound" not in logs)
    return {"action": "push", "ok": True, "version": version, "status": status,
            "gpu": bool(gpu_ok)}


def main() -> int:
    task = read_task()
    print(f"task: {task}")
    if task == "quota":
        res = do_quota()
    elif task == "push":
        res = do_push()
    else:
        res = do_status()
    res["at"] = int(time.time())
    res["when"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    log = load_log()
    log.append(res)
    save_log(log)
    print("RESULT:", json.dumps(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
