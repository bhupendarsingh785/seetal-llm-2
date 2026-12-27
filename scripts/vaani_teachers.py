#!/usr/bin/env python3
"""vaani_teachers.py — VAANI ke liye sab TTS "teachers" se audio banao (distillation).

    python3 scripts/vaani_teachers.py --bhav prem shok krodh vismay
    python3 scripts/vaani_teachers.py --limit 2
Output: data/vaani-teacher/<teacher>/<emotion>_<i>.wav + data/vaani-teacher/manifest.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "data", "vaani-teacher")
SENT = os.path.join(ROOT, "data", "vaani-sentences.jsonl")
WORK = "/scratch/work"

# bhav -> teacher ke emotion/style
PRAKRITI = {"prem": ("happy", 0.45), "haasya": ("happy", 0.95), "shok": ("sad", 0.9),
            "krodh": ("angry", 0.9), "utsaah": ("happy", 1.0), "bhay": ("fear", 0.9),
            "jugupsa": ("serious", 0.8), "vismay": ("surprised", 0.9)}
TV = {"prem": "conv", "haasya": "happy", "shok": "sad", "krodh": "anger",
      "utsaah": "happy", "bhay": "fear", "jugupsa": "disgust", "vismay": "surprise"}


def _piper(text, emo, out):
    model = os.path.join(WORK, "hi_IN-rohan-medium.onnx")
    if not os.path.exists(model):
        return False
    p = subprocess.run([sys.executable, "-m", "piper", "--model", model, "--output_file", out],
                       input=text.encode(), capture_output=True)
    return p.returncode == 0 and os.path.exists(out)


def _tinyvoca(text, emo, out):
    sp = os.path.join(WORK, "tiny-voca", "speak.py")
    if not os.path.exists(sp):
        return False
    p = subprocess.run([sys.executable, sp, text, "--voice", "hi", "--style", TV.get(emo, "neutral"),
                        "--out", out], cwd=os.path.join(WORK, "tiny-voca"), capture_output=True)
    return p.returncode == 0 and os.path.exists(out)


_PIPE = None


def _trim():
    """glibc ko freed memory OS ko wapas dene ko bolo (1.5 GB cgroup limit)."""
    try:
        import ctypes
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception:
        pass


def _kokoro(text, emo, out):
    global _PIPE
    try:
        import numpy as np
        import soundfile as sf
        import torch
        torch.set_num_threads(1)
        from kokoro import KPipeline
        if _PIPE is None:
            _PIPE = KPipeline(lang_code="h")   # ek baar load, warna OOM (exit 137)
        chunks = [np.asarray(a) for _, _, a in _PIPE(text, voice="hf_alpha")]
        if not chunks:
            return False
        sf.write(out, np.concatenate(chunks), 24000)
        _trim()
        return True
    except Exception:
        return False


def _prakriti(text, emo, out):
    try:
        import espeakng_loader
        os.environ.setdefault("PHONEMIZER_ESPEAK_LIBRARY", str(espeakng_loader.get_library_path()))
        os.environ.setdefault("PHONEMIZER_ESPEAK_DATA_PATH", str(espeakng_loader.get_data_path()))
        import soundfile as sf
        from prakriti.tts import Prakriti
        global _P
        try:
            _P
        except NameError:
            _P = Prakriti.from_pretrained()
        em, inten = PRAKRITI.get(emo, ("neutral", 1.0))
        a = _P.synthesize(text, voice="Rasa_F", emotion=em, intensity=inten)
        sf.write(out, a, 24000)
        _trim()
        return True
    except Exception:
        return False


TEACHERS = {"piper": _piper, "tinyvoca": _tinyvoca, "kokoro": _kokoro, "prakriti": _prakriti}


def load_sentences(bhavs=None, limit=None):
    rows = []
    with open(SENT, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    if bhavs:
        rows = [r for r in rows if r["emotion"] in bhavs]
    # ek emotion ke ek-ek sentence
    out, seen = [], {}
    for r in rows:
        seen[r["emotion"]] = seen.get(r["emotion"], 0) + 1
        if limit and seen[r["emotion"]] > limit:
            continue
        out.append(r)
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--bhav", nargs="*", default=None)
    ap.add_argument("--limit", type=int, default=1)
    ap.add_argument("--teacher", nargs="*", default=None)
    ap.add_argument("--max-clips", type=int, default=60,
                    help="ek run me itne clips ke baad ruk jao (chhota batch -> memory free)")
    ap.add_argument("--dry", action="store_true", help="bina synth kiye plan dikhao")
    ap.add_argument("--sent-file", default=None, help="doosri sentences file (jsonl text)")
    a = ap.parse_args(argv)
    if a.sent_file:
        rows = []
        for l in open(a.sent_file, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                rows.append({"text": r["text"], "emotion": r.get("category", "cross")})
    else:
        rows = load_sentences(a.bhav, a.limit)
    names = a.teacher or list(TEACHERS)
    if a.dry:
        todo = sum(1 for r in rows for _ in names)
        print("dry: rows", len(rows), "teachers", names, "=> max", todo, "clips (limit", a.max_clips, ")")
        return 0
    import gc
    os.makedirs(OUTDIR, exist_ok=True)
    man = os.path.join(OUTDIR, "manifest.jsonl")
    n = 0
    with open(man, "a", encoding="utf-8") as mf:
        for idx, r in enumerate(rows):
            for name in names:
                fn = TEACHERS[name]
                d = os.path.join(OUTDIR, name)
                os.makedirs(d, exist_ok=True)
                out = os.path.join(d, f"{r['emotion']}_{idx}.wav")
                if os.path.exists(out):
                    continue
                if fn(r["text"], r["emotion"], out):
                    try:
                        import soundfile as sf
                        info = sf.info(out)
                        dur = round(info.frames / info.samplerate, 2)
                    except Exception:
                        dur = 0
                    mf.write(json.dumps({"text": r["text"], "emotion": r["emotion"], "teacher": name,
                                         "path": os.path.relpath(out, ROOT), "dur": dur}, ensure_ascii=False) + "\n")
                    mf.flush()
                    print(name, r["emotion"], dur, "s")
                    n += 1
                    if n % 10 == 0:
                        gc.collect()
                    if n >= a.max_clips:
                        print("batch khatam:", n, "clips (agle run me aage)")
                        return 0
            n += 0
    print("total clips", n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
