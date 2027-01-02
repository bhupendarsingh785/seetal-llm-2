#!/usr/bin/env python3
"""voice_profiles.py — 30 khaas character awaaz (bhari, darawani, cheekh, phusphus...).

Research (2 Jan 2027):
- sirf pitch badalne se "sped-down tape" lagta hai -> **formant bhi shift karo**
  (formant multiplier 0.75-0.85 = demon/creature)
- Demon: -7 st, slow -20%, dark reverb 20% wet, octave-down copy -14 dB
- Ghost: +2 st, bahut slow, breathy, long hall 40% wet
- Whisper: -2 st, slow, close-mic, light breath
- Gremlin: +3..5 st, fast, short lines
- Deep: pehle se low voice se shuru karo, 3-5 st drop (6-9 = demon)
- Chillaana (shout): +2..3 st, rate +15%, brightness up, thoda distortion
- Calm scary: dheemi, ruki hui, pause — chillaana nahi
"""
from __future__ import annotations
import numpy as np

SR = 24000

# name, pitch_st, formant, rate, reverb_wet, breath, layer, note
PROFILES = {
    "raakshas":   dict(pitch=-7.0, formant=0.80, rate=0.82, reverb=0.22, breath=0.0, layer=-14, note="bhari, dheemi, darawani"),
    "bhoot":      dict(pitch=+2.0, formant=1.10, rate=0.72, reverb=0.40, breath=0.35, layer=-16, note="patli, hawa jaisi"),
    "phusphus":   dict(pitch=-2.0, formant=0.95, rate=0.85, reverb=0.10, breath=0.5, layer=-18, note="kaan me phusphus"),
    "senapati":   dict(pitch=-4.0, formant=0.88, rate=0.92, reverb=0.08, breath=0.0, layer=-20, note="bhari hukmi"),
    "cheekh":     dict(pitch=+3.0, formant=1.05, rate=1.18, reverb=0.12, breath=0.1, layer=None, note="tez cheekh"),
    "dahaad":     dict(pitch=-5.0, formant=0.82, rate=1.10, reverb=0.18, breath=0.0, layer=-12, note="sher jaisi dahaad"),
    "buzurg":     dict(pitch=-1.5, formant=0.92, rate=0.80, reverb=0.06, breath=0.25, layer=None, note="kamzor budha"),
    "baccha":     dict(pitch=+5.0, formant=1.22, rate=1.10, reverb=0.0,  breath=0.0, layer=None, note="nanha bachcha"),
    "chhota_gremlin": dict(pitch=+4.0, formant=1.18, rate=1.25, reverb=0.05, breath=0.05, layer=None, note="chhota, tez"),
    "khatarnak":  dict(pitch=-3.0, formant=0.86, rate=0.78, reverb=0.14, breath=0.15, layer=-20, note="shant par khatarnak"),
    "ghabrahat":  dict(pitch=+2.5, formant=1.08, rate=1.22, reverb=0.05, breath=0.30, layer=None, note="dara hua, tez saans"),
    "dukh":       dict(pitch=-2.5, formant=0.94, rate=0.78, reverb=0.10, breath=0.35, layer=None, note="rona, dheemi"),
    "gussa":      dict(pitch=-1.0, formant=0.90, rate=1.15, reverb=0.05, breath=0.0, layer=-22, note="bhari gussa"),
    "hasna":      dict(pitch=+2.0, formant=1.08, rate=1.12, reverb=0.04, breath=0.05, layer=None, note="hansi wali"),
    "prem":       dict(pitch=+1.0, formant=1.02, rate=0.94, reverb=0.03, breath=0.20, layer=None, note="narm pyaar"),
    "sherni":     dict(pitch=-2.0, formant=0.88, rate=0.95, reverb=0.08, breath=0.05, layer=-22, note="majboot aurat"),
    "jadu":       dict(pitch=+1.5, formant=1.15, rate=0.80, reverb=0.30, breath=0.20, layer=-16, note="jadu wali"),
    "yoddha":     dict(pitch=-3.5, formant=0.85, rate=1.02, reverb=0.06, breath=0.0, layer=-18, note="ladaku"),
    "sant":       dict(pitch=-1.0, formant=0.96, rate=0.82, reverb=0.20, breath=0.10, layer=None, note="shant sant"),
    "majdoor":    dict(pitch=-2.0, formant=0.88, rate=0.95, reverb=0.04, breath=0.10, layer=None, note="bhari, thaka"),
    "dara_hua":   dict(pitch=+3.0, formant=1.10, rate=1.28, reverb=0.06, breath=0.35, layer=None, note="bilkul dara hua"),
    "shant":      dict(pitch=0.0, formant=1.00, rate=0.88, reverb=0.02, breath=0.10, layer=None, note="shant, saaf"),
    "tez":        dict(pitch=+0.5, formant=1.02, rate=1.15, reverb=0.0, breath=0.0, layer=None, note="jaldi bolne wala"),
    "dhimi":      dict(pitch=-1.0, formant=0.95, rate=0.80, reverb=0.08, breath=0.25, layer=None, note="dheemi"),
    "cheekh_dar": dict(pitch=-6.0, formant=0.80, rate=0.70, reverb=0.35, breath=0.15, layer=-10, note="darawani, bhari"),
    "gambhir":    dict(pitch=-3.0, formant=0.90, rate=0.86, reverb=0.10, breath=0.0, layer=None, note="gambhir"),
    "chhota":     dict(pitch=+3.5, formant=1.15, rate=1.05, reverb=0.0, breath=0.0, layer=None, note="chhoti awaaz"),
    "bhaari":     dict(pitch=-4.5, formant=0.84, rate=0.88, reverb=0.10, breath=0.0, layer=-18, note="bahut bhaari"),
    "halki":      dict(pitch=+2.0, formant=1.08, rate=1.0, reverb=0.03, breath=0.15, layer=None, note="halki, saaf"),
    "khiladi":    dict(pitch=+1.0, formant=1.05, rate=1.10, reverb=0.0, breath=0.0, layer=None, note="khelkud wali"),
}


def pitch_shift(a: np.ndarray, st: float) -> np.ndarray:
    if abs(st) < 0.05:
        return a
    f = 2.0 ** (st / 12.0)
    n = max(1, int(len(a) / f))
    return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)


def formant_shift(a: np.ndarray, ratio: float) -> np.ndarray:
    """Simple spectral-envelope warp (cepstral smoothing + FFT warp)."""
    if abs(ratio - 1.0) < 0.02 or len(a) < 512:
        return a
    n = len(a)
    S = np.fft.rfft(a)
    mag = np.abs(S); ph = np.angle(S)
    # envelope: smooth in log domain (cepstral)
    logm = np.log(mag + 1e-6)
    cep = np.fft.irfft(logm)
    keep = 30
    cep[keep:-keep] = 0
    env = np.exp(np.fft.rfft(cep).real)
    # warp envelope
    idx = np.arange(len(env)) / ratio
    idx = np.clip(idx, 0, len(env) - 1)
    env_w = np.interp(idx, np.arange(len(env)), env)
    gain = env_w / (env + 1e-9)
    return np.fft.irfft(mag * gain * np.exp(1j * ph), n=n).astype(np.float32)


def reverb(a: np.ndarray, wet: float) -> np.ndarray:
    if wet <= 0.01:
        return a
    d = int(SR * 0.06)
    out = a.copy()
    for k in range(1, 4):
        g = wet * (0.6 ** k)
        if d * k < len(a):
            out[d * k:] += a[:len(a) - d * k] * g
    return out.astype(np.float32)


def breath_noise(a: np.ndarray, amt: float, rng=None) -> np.ndarray:
    if amt <= 0.01:
        return a
    rng = rng or np.random.default_rng(0)
    noise = rng.normal(0, 1, len(a)).astype(np.float32) * amt * 0.06
    return (a + noise).astype(np.float32)


def apply(a: np.ndarray, profile: str) -> np.ndarray:
    p = PROFILES.get(profile)
    if not p:
        return a
    x = pitch_shift(a, p["pitch"])
    x = formant_shift(x, p["formant"])
    x = breath_noise(x, p.get("breath", 0.0))
    x = reverb(x, p.get("reverb", 0.0))
    if p.get("layer"):
        g = 10 ** (p["layer"] / 20.0)
        low = pitch_shift(x, -12.0)
        if len(low) > len(x):
            low = low[:len(x)]
        else:
            low = np.pad(low, (0, len(x) - len(low)))
        x = x + low * g
    m = float(np.abs(x).max()) or 1.0
    return (x / m * 0.85).astype(np.float32)


if __name__ == "__main__":
    print("profiles:", len(PROFILES))
    print(", ".join(PROFILES))
