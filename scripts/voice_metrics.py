#!/usr/bin/env python3
"""voice_metrics.py — bhav clips ke liye WER/CER + DNSMOS (quality MOS).

    python3 scripts/voice_metrics.py
Output: reports/voice-metrics.json + table print
"""
from __future__ import annotations

import io
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = {
    "prem": "इस बात में दुलार है।",
    "haasya": "इस बात में खिलखिलाहट है।",
    "shok": "सिसकी — यही इस बात का भाव है।",
    "krodh": "इस बात में क्रोध है।",
    "utsaah": "इस काम में जोश है।",
    "bhay": "इस बात में बेचैनी है।",
    "jugupsa": "घृणा — यही इस बात का भाव है।",
    "vismay": "सच में?!",
}


def norm(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[।!?.,—\-–:\"'()]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def edit(a, b):
    """levenshtein on lists"""
    n, m = len(a), len(b)
    dp = list(range(m + 1))
    for i in range(1, n + 1):
        prev, dp[0] = dp[0], i
        for j in range(1, m + 1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + (a[i - 1] != b[j - 1]))
            prev = cur
    return dp[m]


def wer(ref: str, hyp: str) -> float:
    r, h = norm(ref).split(), norm(hyp).split()
    if not r:
        return 1.0
    return round(edit(r, h) / len(r), 3)


def cer(ref: str, hyp: str) -> float:
    r, h = list(norm(ref).replace(" ", "")), list(norm(hyp).replace(" ", ""))
    if not r:
        return 1.0
    return round(edit(r, h) / len(r), 3)


def decode_mp3(path: str):
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    p = subprocess.run([ff, "-v", "error", "-i", path, "-f", "wav", "-"], capture_output=True)
    w = wave.open(io.BytesIO(p.stdout))
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return a, w.getframerate()


def main() -> int:
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    from speechmos import dnsmos

    wm = WhisperModel("small", device="cpu", compute_type="int8")
    out = {}
    for e, ref in CLIPS.items():
        p = os.path.join(ROOT, "web", "bhav", f"{e}.mp3")
        a, sr = decode_mp3(p)
        segs, _ = wm.transcribe(a, beam_size=2, language="hi")
        hyp = " ".join(s.text.strip() for s in segs)
        a16 = resample_poly(a, 2, 3) if sr == 24000 else a
        d = dnsmos.run(a16.astype(np.float32), 16000)
        out[e] = {"ref": ref, "hyp": hyp, "wer": wer(ref, hyp), "cer": cer(ref, hyp),
                  "dnsmos_ovrl": round(float(d["ovrl_mos"]), 2),
                  "sig": round(float(d["sig_mos"]), 2),
                  "bak": round(float(d["bak_mos"]), 2),
                  "p808": round(float(d["p808_mos"]), 2)}
        print(e, "WER", out[e]["wer"], "CER", out[e]["cer"], "OVRL", out[e]["dnsmos_ovrl"])
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "voice-metrics.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("mean WER", round(sum(v["wer"] for v in out.values()) / len(out), 3),
          "| mean OVRL", round(sum(v["dnsmos_ovrl"] for v in out.values()) / len(out), 2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
