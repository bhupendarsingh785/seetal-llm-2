#!/usr/bin/env python3
"""trained_vs_pending.py — kaun sa model train ho chuka, kaun pending. Sab trained? batata hai.

    python3 scripts/trained_vs_pending.py
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def status() -> dict:
    st = {}
    rep = os.path.join(ROOT, "reports", "kaggle-mid-kaggle_report.json")
    st["text_mid"] = os.path.exists(rep)
    kst = json.load(open(os.path.join(ROOT, "reports", "kaggle-status.json"), encoding="utf-8"))
    st["text_kernel"] = kst.get("seetal-gpu-v2")
    st["vaani_kernel"] = kst.get("seetal-vaani-train")
    st["vaani_audit"] = os.path.exists(os.path.join(ROOT, "reports", "vaani-audit.json"))
    st["seetal_tts"] = os.path.exists(os.path.join(ROOT, "checkpoints", "seetal_tts.pt"))
    st["video_model"] = any(
        os.path.exists(os.path.join(ROOT, p)) for p in
        ("reports/video-model.pt", "checkpoints/video.pt"))
    return st


def all_trained(s: dict) -> bool:
    return bool(s.get("text_mid") and s.get("vaani_audit") and s.get("video_model"))


def main() -> int:
    s = status()
    for k, v in s.items():
        print(f"{k:<14} {v}")
    print("ALL TRAINED" if all_trained(s) else "PENDING — sab train nahi hua")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
