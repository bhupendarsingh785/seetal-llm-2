#!/usr/bin/env python3
"""vaani_dataset.py — VAANI (Kokoro-82M fine-tune) ka dataset banata hai.

    python3 scripts/vaani_dataset.py                 # data/vaani-dataset/
    python3 scripts/vaani_dataset.py --min-dur 3.0   # chhoti clips jod kar >= 3s
    python3 scripts/vaani_dataset.py --dry

Input : data/vaani-teacher/manifest.jsonl  (text, emotion, teacher, path, dur)
Output: data/vaani-dataset/
          wavs/NNNN.wav      24 kHz mono 16-bit
          train.csv          id,target_audio,text   (Kokoro recipe format)
          meta.json          counts, emotions, teachers, total seconds

Niyam:
  - sab 24 kHz mono me resample (linear)
  - min-dur se chhoti clip ko usi teacher+emotion ke agle clip se jodo
    (text bhi jod do, beech me ek chhota silence)
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "data", "vaani-teacher", "manifest.jsonl")
OUT = os.path.join(ROOT, "data", "vaani-dataset")
SR = 24000


def read_wav(path: str):
    """-> (sample_rate, float32 mono in [-1, 1])"""
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        ch = w.getnchannels()
        sw = w.getsampwidth()
        raw = w.readframes(n)
    if sw == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif sw == 1:
        x = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    else:
        raise ValueError(f"sampwidth {sw} not supported: {path}")
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return sr, x


def resample_linear(x: np.ndarray, sr: int, target: int = SR) -> np.ndarray:
    """Simple linear resample (enough for TTS dataset prep)."""
    if sr == target or len(x) == 0:
        return x.astype(np.float32)
    n = int(round(len(x) * target / sr))
    idx = np.linspace(0, len(x) - 1, n)
    return np.interp(idx, np.arange(len(x)), x).astype(np.float32)


def write_wav(path: str, x: np.ndarray, sr: int = SR) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    y = np.clip(x, -1.0, 1.0)
    pcm = (y * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def join_clips(clips, min_dur: float, sr: int = SR, gap_s: float = 0.12):
    """Chhoti clips ko jodo jab tak >= min_dur ho. -> [(samples, text)]"""
    out = []
    buf, texts = [], []
    gap = np.zeros(int(sr * gap_s), dtype=np.float32)
    for x, text in clips:
        buf.append(x)
        buf.append(gap)
        texts.append(text)
        dur = sum(len(b) for b in buf) / sr
        if dur >= min_dur:
            out.append((np.concatenate(buf), " ".join(texts)))
            buf, texts = [], []
    if buf and sum(len(b) for b in buf) / sr >= min_dur:
        out.append((np.concatenate(buf), " ".join(texts)))
    return out


def build(manifest: str = MANIFEST, out: str = OUT, min_dur: float = 3.0,
          max_dur: float = 25.0, dry: bool = False) -> dict:
    rows = [json.loads(l) for l in open(manifest, encoding="utf-8") if l.strip()]
    groups: dict[tuple, list] = {}
    for r in rows:
        groups.setdefault((r.get("teacher", ""), r.get("emotion", "")), []).append(r)

    wav_dir = os.path.join(out, "wavs")
    csv_rows = []
    n = 0
    total_s = 0.0
    for key in sorted(groups):
        clips = []
        for r in groups[key]:
            sr, x = read_wav(os.path.join(ROOT, r["path"]))
            x = resample_linear(x, sr)
            clips.append((x, r["text"]))
        for samples, text in join_clips(clips, min_dur):
            dur = len(samples) / SR
            if dur > max_dur:
                samples = samples[: int(max_dur * SR)]
                dur = max_dur
            n += 1
            total_s += dur
            name = f"{n:04d}.wav"
            if not dry:
                write_wav(os.path.join(wav_dir, name), samples)
            csv_rows.append({"id": f"{n:04d}", "target_audio": f"wavs/{name}", "text": text,
                             "emotion": key[1]})

    meta = {"clips": n, "seconds": round(total_s, 1), "sr": SR,
            "min_dur": min_dur, "groups": len(groups),
            "emotions": sorted({k[1] for k in groups}),
            "teachers": sorted({k[0] for k in groups})}
    if not dry:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "train.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id", "target_audio", "text", "emotion"])
            w.writeheader()
            w.writerows(csv_rows)
        json.dump(meta, open(os.path.join(out, "meta.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    return meta


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=MANIFEST)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--min-dur", type=float, default=3.0)
    ap.add_argument("--max-dur", type=float, default=25.0)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    meta = build(a.manifest, a.out, a.min_dur, a.max_dur, a.dry)
    print(json.dumps(meta, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
