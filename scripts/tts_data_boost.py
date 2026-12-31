#!/usr/bin/env python3
"""tts_data_boost.py — TTS data badhao: audio-video human-samples (Common Voice CC0, text ke saath)
ko vaani-dataset (id,target_audio,text,emotion) me jodo. (task #42, 31 Dec)

    python3 scripts/tts_data_boost.py            # dry: kitne mile
    python3 scripts/tts_data_boost.py --write    # train.csv + wavs me jodo
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(ROOT, "data", "audio-video", "training-index.jsonl")
VD = os.path.join(ROOT, "data", "vaani-dataset")
CSV = os.path.join(VD, "train.csv")
WAVS = os.path.join(VD, "wavs")


def candidates() -> list:
    out = []
    if not os.path.exists(IDX):
        return out
    for line in open(IDX, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("kind") != "audio" or not r.get("text"):
            continue
        if not os.path.exists(r.get("path", "")):
            continue
        out.append(r)
    return out


def to_wav(src: str, dst: str) -> bool:
    try:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", src, "-ar", "22050", "-ac", "1", dst],
                       capture_output=True, timeout=120)
        return os.path.exists(dst) and os.path.getsize(dst) > 1000
    except Exception:
        return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    cand = candidates()
    print("candidates (audio + text):", len(cand))
    if not a.write:
        return 0
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    have = {r["target_audio"] for r in rows}
    nxt = max(int(r["id"]) for r in rows if str(r["id"]).isdigit()) + 1
    os.makedirs(WAVS, exist_ok=True)
    added = 0
    for r in cand:
        fn = "wavs/%05d.wav" % nxt
        if fn in have:
            continue
        if not to_wav(r["path"], os.path.join(VD, fn)):
            continue
        rows.append({"id": "%05d" % nxt, "target_audio": fn, "text": r["text"],
                     "emotion": r.get("emotion") or "neutral"})
        nxt += 1
        added += 1
    with open(CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "target_audio", "text", "emotion"])
        w.writeheader()
        w.writerows(rows)
    print("added:", added, "total rows:", len(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
