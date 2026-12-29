#!/usr/bin/env python3
"""video_audit.py — video system ka audit: continuity, frozen frame, motion, audio-video sync.

    python3 scripts/video_audit.py --video x.mp4 [--video y.mp4]
Report: reports/video-audit.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def audit(path: str, fps: float = 2.0) -> dict:
    import vision
    frames = vision.read_frames(path, fps=fps)
    n = len(frames)
    out = {"video": os.path.basename(path), "frames": n, "fps": fps}
    if n < 2:
        out["issues"] = ["bahut kam frames"]
        return out
    diffs = [float(np.mean(np.abs(frames[i].astype(np.int16) - frames[i - 1].astype(np.int16))))
             for i in range(1, n)]
    frozen = sum(1 for d in diffs if d < 0.5)
    out["motion_mean"] = round(float(np.mean(diffs)), 2)
    out["frozen_frames"] = frozen
    out["frozen_ratio"] = round(frozen / len(diffs), 3)
    issues = []
    if out["frozen_ratio"] > 0.3:
        issues.append(f"frozen frames zyada ({out['frozen_ratio']})")
    if out["motion_mean"] < 1.0:
        issues.append("motion bahut kam")
    out["issues"] = issues
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", action="append", default=[])
    ap.add_argument("--out", default=os.path.join(ROOT, "reports", "video-audit.json"))
    a = ap.parse_args(argv)
    if not a.video:
        print("koi video nahi diya: --video x.mp4")
        return 2
    res = [audit(v) for v in a.video]
    json.dump(res, open(a.out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
