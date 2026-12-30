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
KERNEL = "shivanisharma097/seetal-gpu-v2"
OLD_KERNEL = "shivanisharma097/seetal-gpu-probe"
DATASET = "shivanisharma097/seetal-data"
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


def _kernel_state(out):
    """'KernelWorkerStatus.ERROR' -> 'ERROR'."""
    m = re.search(r"KernelWorkerStatus\.(\w+)", out or "")
    return m.group(1) if m else "UNKNOWN"


def do_status():
    codes = []
    codes.append(sh(["kaggle", "--version"])[0])
    codes.append(sh(["kaggle", "datasets", "list", "-m"])[0])
    codes.append(sh(["kaggle", "datasets", "files", DATASET])[0])
    codes.append(sh(["kaggle", "kernels", "list", "-m"])[0])
    c1, o1 = sh(["kaggle", "kernels", "status", OLD_KERNEL])
    c2, o2 = sh(["kaggle", "kernels", "status", KERNEL])
    codes += [c1, c2]
    codes.append(sh(["kaggle", "quota"])[0])
    api_ok = all(c == 0 for c in codes)
    kernels = {OLD_KERNEL: _kernel_state(o1), KERNEL: _kernel_state(o2)}
    # active kernel hi maayne rakhta hai — purana (deprecated) kernel ERROR ho
    # to poora system fail nahi dikhna chahiye.
    kernels_ok = kernels[KERNEL] in ("COMPLETE", "RUNNING", "QUEUED")
    return {"action": "status", "api_ok": api_ok, "kernels": kernels,
            "active_kernel": KERNEL, "kernels_ok": kernels_ok,
            "note": "COMPLETE = kernel khatam; training success ke liye push ka gpu field dekho",
            "ok": bool(api_ok and kernels_ok)}


def do_quota():
    code, out = sh(["kaggle", "quota"])
    gpu = re.search(r"GPU\s+([\d.]+)h\s+([\d.]+)h\s+([\d.]+)h", out)
    info = {}
    if gpu:
        info = {"gpu_used_h": float(gpu.group(1)),
                "gpu_remaining_h": float(gpu.group(2))}
    return {"action": "quota", "ok": code == 0, **info}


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
    if code != 0 or "Kernel push error" in out or version is None:
        return {"action": "push", "ok": False, "exit": code,
                "error": out.strip()[-300:], "version": None}

    deadline = time.time() + 15 * 60
    states = []
    status = ""
    while time.time() < deadline:
        time.sleep(20)
        _, s = sh(["kaggle", "kernels", "status", KERNEL], timeout=120)
        status = _kernel_state(s)
        states.append(status)
        print(f"{len(states)}: {status}")
        if status in ("COMPLETE", "ERROR", "CANCEL"):
            break

    _, logs = sh(["kaggle", "kernels", "logs", KERNEL], timeout=180)
    gpu_ok = "CUDA_OK" in logs          # notebook ka torch.cuda probe
    blocked = "BLOCKED_NO_GPU" in logs
    ok = (status == "COMPLETE") and bool(gpu_ok) and not blocked
    return {"action": "push", "ok": ok, "version": version,
            "status": status, "states": states[-6:], "gpu": bool(gpu_ok),
            "blocked_no_gpu": bool(blocked),
            "note": "ok = COMPLETE + CUDA_OK + not BLOCKED_NO_GPU"}


def main(task=None) -> int:
    task = (task or read_task()).strip().lower()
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
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
