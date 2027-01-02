#!/usr/bin/env python3
"""voice_engine.py — 72 VAANI voices + bhav (emotion) prosody engine.

Kokoro par: speed = bhav rate x voice rate (Kokoro phoneme-duration scale — precise)
pitch = bhav pitch_st + voice pitch_st (semitones, resample se)
intensity 0..1 = bhav ka asar kitna
Research: Kokoro ka emotion control sirf voice+speed hai (snackonai 2026), isliye
bhav ko speed + pitch + pause se banate hain; SSML-lite break/emphasis bhi.
"""
from __future__ import annotations
import json, os, sys, math
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from seetal_tts.bhav import prosody, BHAVS

SR = 24000
VOICES_PATH = os.path.join(ROOT, "data", "vaani-voices.json")


def load_voices(path: str = VOICES_PATH) -> dict:
    d = json.load(open(path, encoding="utf-8"))
    return {v["id"]: v for v in d.get("voices", [])}


KOKORO_HINDI = ("hf_alpha", "hf_beta", "hm_omega", "hm_psi")
FEM_KOKORO = ("hf_alpha", "hf_beta")
MALE_KOKORO = ("hm_omega", "hm_psi")


def resolve_base_voice(v: dict, idx: int = 0) -> str:
    """Kokoro Hindi ke 4 hi voices hain. Piper/Prakriti wale naam Kokoro me 404 dete hain
    -> gender ke hisaab se Kokoro voice par fallback, pitch/rate se alag rakhte hain."""
    bv = v.get("base_voice", "")
    if bv in KOKORO_HINDI:
        return bv
    pool = FEM_KOKORO if v.get("gender") == "f" else MALE_KOKORO
    return pool[idx % len(pool)]


def pitch_shift(a: np.ndarray, semitones: float) -> np.ndarray:
    """Resample se pitch shift (duration bhi badalta hai, par bhav me theek)."""
    if abs(semitones) < 0.05:
        return a
    f = 2.0 ** (semitones / 12.0)
    n = max(1, int(len(a) / f))
    idx = np.linspace(0, len(a) - 1, n)
    return np.interp(idx, np.arange(len(a)), a).astype(np.float32)


def split_sentences(text: str) -> list[str]:
    out, cur = [], ""
    for ch in text:
        cur += ch
        if ch in "।.!?।":
            out.append(cur.strip()); cur = ""
    if cur.strip():
        out.append(cur.strip())
    return [s for s in out if s]


def synth(text: str, voice_id: str, bhav: str = "neutral", intensity: float = 1.0,
          pipe=None, voices=None) -> np.ndarray:
    """text -> float32 audio. voice + bhav + intensity."""
    from kokoro import KPipeline
    voices = voices or load_voices()
    v = voices.get(voice_id) or next(iter(voices.values()))
    idx = list(voices).index(voice_id) if voice_id in voices else 0
    bv = resolve_base_voice(v, idx)
    if pipe is None:
        pipe = KPipeline(lang_code="h")
        try:                      # VAANI fine-tuned ckpt ho to chadhao (na ho to Kokoro base)
            from vaani_ckpt import apply as apply_ckpt
            apply_ckpt(pipe)
        except Exception:
            pass
    rate_b, pitch_b = prosody(bhav)
    rate = (v.get("rate") or 1.0) * (1 + (rate_b - 1) * intensity)
    pitch = (v.get("pitch_st") or 0) + pitch_b * intensity
    parts = []
    for sent in split_sentences(text):
        outs = list(pipe(sent, voice=bv, speed=max(0.6, min(1.6, rate))))
        a = np.concatenate([o.audio.numpy() if hasattr(o.audio, "numpy") else np.asarray(o.audio) for o in outs]).astype(np.float32)
        a = pitch_shift(a, pitch)
        parts.append(a)
        parts.append(np.zeros(int(SR * (0.45 if bhav in ("shok", "chinta") else 0.28)), dtype=np.float32))
    out = np.concatenate(parts)
    prof = v.get("profile")
    if prof:
        from voice_profiles import apply as apply_profile
        out = apply_profile(out, prof)
    m = float(np.abs(out).max()) or 1.0
    return (out / m * 0.85).astype(np.float32)


def write_wav(a: np.ndarray, path: str) -> int:
    import wave
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    return len(a)


if __name__ == "__main__":
    vs = load_voices()
    print("voices:", len(vs), "bhavs:", len(BHAVS))
    print("sample:", list(vs)[:10])
