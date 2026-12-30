#!/usr/bin/env python3
"""vaani_audit.py — VAANI kernel log se kamiyan nikaalo.

    kaggle kernels logs shivanisharma097/seetal-vaani-train > /tmp/vaani.log
    python3 scripts/vaani_audit.py /tmp/vaani.log     -> reports/vaani-audit.json
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def audit(text: str) -> dict:
    out = {"issues": [], "checks": {}}
    m = re.findall(r"Valid entries\s*:\s*(\d+)", text)
    out["checks"]["valid_entries"] = int(m[-1]) if m else None
    if not m:
        out["issues"].append("Valid entries line nahi mila (G2P/prepare fail?)")

    sp = re.findall(r"Split: train=(\d+), val=(\d+)", text)
    out["checks"]["split"] = (int(sp[-1][0]), int(sp[-1][1])) if sp else None

    s1 = re.findall(r"Epoch \[(\d+)/(\d+)\]", text)
    out["checks"]["stage1_max_epoch"] = f"{s1[-1][0]}/{s1[-1][1]}" if s1 else None
    s2 = re.findall(r"Epoch \[(\d+)/(\d+)\], Step \[(\d+)/(\d+)\], Loss", text)
    out["checks"]["stage2_max"] = (f"{s2[-1][0]}/{s2[-1][1]}", f"{s2[-1][2]}/{s2[-1][3]}") if s2 else None

    vloss = re.findall(r"Validation loss:\s*([\d.]+)", text)
    out["checks"]["stage1_val_loss"] = float(vloss[-1]) if vloss else None

    failed = re.findall(r"FAILED:\s*(\[[^\]]*\])", text)
    out["checks"]["eval_failed"] = failed[-1] if failed else None
    out["checks"]["eval_done"] = "Done. Listen to outputs in" in text
    out["checks"]["first_stage_missing"] = "first_stage.pth not found" in text
    out["checks"]["no_valid_entries"] = "No valid entries" in text
    out["checks"]["g2p_fail"] = "G2P failures" in text

    # kamiyan
    if out["checks"]["no_valid_entries"]:
        out["issues"].append("No valid entries — G2P/wavs fail")
    if out["checks"]["first_stage_missing"]:
        out["issues"].append("first_stage.pth missing — stage 1 complete nahi hua")
    if out["checks"]["eval_failed"] and out["checks"]["eval_failed"] != "[]":
        out["issues"].append(f"eval FAILED epochs: {out['checks']['eval_failed']}")
    if not out["checks"]["eval_done"]:
        out["issues"].append("eval step tak nahi pahuncha")
    s2m = out["checks"]["stage2_max"]
    if s2m and s2m[0].split("/")[0] != s2m[0].split("/")[1]:
        out["issues"].append(f"stage 2 adhoora: epoch {s2m[0]} (last step {s2m[1]})")
    if not s2m and not out["checks"]["first_stage_missing"]:
        out["issues"].append("stage 2 ka koi line nahi")
    out["issue_count"] = len(out["issues"])
    return out


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    text = open(argv[0], encoding="utf-8", errors="replace").read() if argv else sys.stdin.read()
    res = audit(text)
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    p = os.path.join(ROOT, "reports", "vaani-audit.json")
    json.dump(res, open(p, "w", encoding="utf-8"), indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
