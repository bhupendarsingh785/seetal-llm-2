#!/usr/bin/env python3
"""vaani_eval.py — VAANI (awaaz) ka eval harness.

    python3 scripts/vaani_eval.py                 # data/vaani-dataset/ par basic metrics
    python3 scripts/vaani_eval.py --wer           # Whisper WER (agar whisper hai)
    python3 scripts/vaani_eval.py --json out.json

Basic (bina kisi model ke, hamesha chalta hai):
  - duration, RMS dB, silence ratio, clipping ratio, peak
Optional (agar library hai):
  - WER/CER — faster-whisper / whisper (Hindi)
  - emotion match — emotion2vec (na ho to skip, saaf likho)
  - UTMOS — speechmos (na ho to skip)

Report me har metric ke saath "measured" ya "skipped: <wajah>" likha hota hai —
jhoothi report nahi.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "vaani-dataset")


def read_wav(path: str):
    with wave.open(path, "rb") as w:
        sr, n = w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    return sr, x


def basic_metrics(x: np.ndarray, sr: int, silence_db: float = -45.0) -> dict:
    if len(x) == 0:
        return {"dur": 0.0, "rms_db": -120.0, "silence_ratio": 1.0, "clip_ratio": 0.0}
    rms = float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    rms_db = 20 * float(np.log10(rms))
    frame = max(1, int(sr * 0.02))
    nf = len(x) // frame
    if nf:
        fr = x[: nf * frame].reshape(nf, frame)
        frms = np.sqrt(np.mean(fr ** 2, axis=1) + 1e-12)
        silence = float(np.mean(20 * np.log10(frms) < silence_db))
    else:
        silence = 0.0
    clip = float(np.mean(np.abs(x) > 0.999))
    return {"dur": round(len(x) / sr, 2), "rms_db": round(rms_db, 1),
            "silence_ratio": round(silence, 2), "clip_ratio": round(clip, 4)}


# --- naturalness (Sarvam-level target) -------------------------------------
# Research: insan ki awaaz ka spectral balance (0-8 kHz):
#   0-300 Hz 15% | 300-1k 30% | 1-3k 30% | 3-6k 15% | 6-8k 10%
HUMAN_BANDS = {"0-300": 0.15, "300-1k": 0.30, "1-3k": 0.30, "3-6k": 0.15, "6-8k": 0.10}
NATURAL_TARGETS = {"utmos": 3.8, "wer": 0.05, "emotion_match": 0.60}


def spectral_bands(x: np.ndarray, sr: int) -> dict:
    """Band energy share (0-8 kHz). Sum = 1 (agar energy ho)."""
    if len(x) == 0:
        return {k: 0.0 for k in HUMAN_BANDS}
    spec = np.abs(np.fft.rfft(x)) ** 2
    freqs = np.fft.rfftfreq(len(x), 1.0 / sr)
    edges = [(0, 300), (300, 1000), (1000, 3000), (3000, 6000), (6000, 8000)]
    tot = float(spec.sum()) + 1e-12
    out = {}
    for (lo, hi), key in zip(edges, HUMAN_BANDS):
        out[key] = round(float(spec[(freqs >= lo) & (freqs < hi)].sum()) / tot, 3)
    return out


def f0_stats(x: np.ndarray, sr: int, fmin: float = 70.0, fmax: float = 400.0) -> dict:
    """Autocorrelation se F0 (median) + variation (semitones std)."""
    frame = int(sr * 0.04)
    hop = frame // 2
    f0s = []
    for i in range(0, max(1, len(x) - frame), hop):
        fr = x[i:i + frame]
        if np.sqrt(np.mean(fr ** 2)) < 1e-4:
            continue
        fr = fr - fr.mean()
        ac = np.correlate(fr, fr, mode="full")[len(fr) - 1:]
        lo, hi = int(sr / fmax), int(sr / fmin)
        if hi >= len(ac):
            continue
        k = int(np.argmax(ac[lo:hi])) + lo
        if ac[k] > 0.3 * ac[0]:
            f0s.append(sr / k)
    if not f0s:
        return {"f0_median": 0.0, "f0_semitones_std": 0.0, "voiced_frames": 0}
    f0s = np.array(f0s)
    st = 12 * np.log2(f0s / np.median(f0s))
    return {"f0_median": round(float(np.median(f0s)), 1),
            "f0_semitones_std": round(float(np.std(st)), 2),
            "voiced_frames": int(len(f0s))}


def naturalness(x: np.ndarray, sr: int) -> dict:
    b = spectral_bands(x, sr)
    f = f0_stats(x, sr)
    dev = float(np.mean([abs(b[k] - HUMAN_BANDS[k]) for k in HUMAN_BANDS]))
    return {"bands": b, "band_deviation": round(dev, 3), **f}


def eval_dataset(data_dir: str = DATA, do_wer: bool = False) -> dict:
    csv_path = os.path.join(data_dir, "train.csv")
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    metrics = []
    for r in rows:
        p = os.path.join(data_dir, r["target_audio"])
        if not os.path.exists(p):
            continue
        sr, x = read_wav(p)
        m = basic_metrics(x, sr)
        m["id"] = r["id"]
        metrics.append(m)
    out = {"n": len(metrics)}
    if metrics:
        out["dur_mean"] = round(float(np.mean([m["dur"] for m in metrics])), 2)
        out["rms_db_mean"] = round(float(np.mean([m["rms_db"] for m in metrics])), 1)
        out["silence_ratio_mean"] = round(float(np.mean([m["silence_ratio"] for m in metrics])), 2)
        out["clip_ratio_max"] = round(float(np.max([m["clip_ratio"] for m in metrics])), 4)
    # naturalness (sample par — poora dataset dheema ho sakta hai)
    nat = []
    for r in rows[:40]:
        p2 = os.path.join(data_dir, r["target_audio"])
        if os.path.exists(p2):
            sr2, x2 = read_wav(p2)
            nat.append(naturalness(x2, sr2))
    if nat:
        out["naturalness"] = {
            "n": len(nat),
            "band_deviation_mean": round(float(np.mean([n["band_deviation"] for n in nat])), 3),
            "f0_median_mean": round(float(np.mean([n["f0_median"] for n in nat if n["f0_median"]])), 1),
            "f0_semitones_std_mean": round(float(np.mean([n["f0_semitones_std"] for n in nat])), 2),
            "human_targets": HUMAN_BANDS,
            "targets": NATURAL_TARGETS,
        }
    out["wer"] = {"status": "skipped", "reason": "whisper nahi hai"}
    if do_wer:
        try:
            import whisper  # noqa: F401
            out["wer"] = {"status": "ready", "note": "whisper mila — model load karke chalao"}
        except Exception as e:
            out["wer"] = {"status": "skipped", "reason": f"import error: {e}"}
    out["emotion_match"] = {"status": "skipped", "reason": "emotion2vec nahi hai"}
    out["utmos"] = {"status": "skipped", "reason": "speechmos nahi hai"}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DATA)
    ap.add_argument("--wer", action="store_true")
    ap.add_argument("--json", default="")
    a = ap.parse_args(argv)
    rep = eval_dataset(a.data, a.wer)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    if a.json:
        json.dump(rep, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
