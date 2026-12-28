#!/usr/bin/env python3
"""vaani_train.py — VAANI (Kokoro-82M fine-tune) ka training launcher.

    python3 scripts/vaani_train.py --check      # taiyari ka report (kuch nahi chalta)
    python3 scripts/vaani_train.py --plan       # kya-kya chalega, kaise
    python3 scripts/vaani_train.py --launch     # asli training (GPU chahiye)

Readiness check (har cheez ka sach):
  - dataset: data/vaani-dataset/train.csv + wavs
  - GPU: torch.cuda + VRAM >= 12 GB
  - deps: torch, numpy; recipe repo (Jeevav62/tts-finetune-recipes)
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "vaani-dataset")
MIN_VRAM_GB = 12.0
MIN_CLIPS = 200


def readiness(data_dir: str = DATA) -> dict:
    """Dataset + GPU ki taiyari — sirf sach, koi guess nahi."""
    rep = {"dataset": {}, "gpu": {}, "ready": False}
    csv_path = os.path.join(data_dir, "train.csv")
    if os.path.exists(csv_path):
        rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
        wavs = [r for r in rows if os.path.exists(os.path.join(data_dir, r["target_audio"]))]
        rep["dataset"] = {"csv_rows": len(rows), "wavs_found": len(wavs),
                          "ok": len(wavs) >= MIN_CLIPS}
    else:
        rep["dataset"] = {"csv_rows": 0, "wavs_found": 0, "ok": False,
                          "note": "train.csv nahi hai — pehle vaani_dataset.py chalao"}

    try:
        import torch
        cuda = bool(torch.cuda.is_available())
        if cuda:
            gb = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
            rep["gpu"] = {"cuda": True, "vram_gb": round(gb, 1),
                          "name": torch.cuda.get_device_name(0),
                          "ok": gb >= MIN_VRAM_GB}
        else:
            rep["gpu"] = {"cuda": False, "ok": False, "note": "GPU nahi mila"}
    except Exception as e:
        rep["gpu"] = {"cuda": False, "ok": False, "note": f"torch nahi: {e}"}

    rep["ready"] = bool(rep["dataset"].get("ok") and rep["gpu"].get("ok"))
    return rep


PLAN = [
    "1. dataset: python3 scripts/vaani_dataset.py  (24 kHz mono + train.csv)",
    "2. eval (basic): python3 scripts/vaani_eval.py",
    "3. recipe: git clone https://github.com/Jeevav62/tts-finetune-recipes",
    "4. config: stage2.batch_size=1, joint_epoch=99, max_len=180 (16 GB config)",
    "5. GPU: python3 scripts/vaani_train.py --launch",
    "6. eval (WER/emotion/UTMOS) + report: reports/vaani-train.json",
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--launch", action="store_true")
    ap.add_argument("--data", default=DATA)
    a = ap.parse_args(argv)

    if a.plan:
        print("\n".join(PLAN))
        return 0

    rep = readiness(a.data)
    if a.check or not a.launch:
        print(json.dumps(rep, ensure_ascii=False, indent=1))
        return 0

    if not rep["ready"]:
        print("RUKO — taiyari nahi hai:")
        print(json.dumps(rep, ensure_ascii=False, indent=1))
        return 2

    recipe = os.path.join(ROOT, "third_party", "tts-finetune-recipes")
    if not os.path.exists(recipe):
        os.makedirs(os.path.dirname(recipe), exist_ok=True)
        r = subprocess.run(["git", "clone", "--depth", "1",
                            "https://github.com/Jeevav62/tts-finetune-recipes", recipe])
        if r.returncode != 0:
            print("recipe clone fail")
            return 3
    print("recipe:", recipe)
    print("ab recipe ka kokoro train script chalao (config: stage2.batch_size=1, max_len=180)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
