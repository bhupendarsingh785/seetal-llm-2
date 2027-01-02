# AWAAZ — 72 voices upgrade + research (2 Jan 2027)

## Jo galti pakdi gayi
| # | Galti | Saboot | Fix |
|---|---|---|---|
| 1 | **15/30 voices 404** — `base_voice` Kokoro me nahi tha (piper `hi_IN-rohan`, prakriti `Rasa_F`) | job log: 404 Client Error | `resolve_base_voice()`: sirf 4 Kokoro Hindi voices (hf_alpha, hf_beta, hm_omega, hm_psi); baaki gender ke hisaab se fallback |
| 2 | **72 me 16 voices duplicate** (base+pitch+rate+bhav same) | unique combos 56/72 | duplicate ko pitch +0.25 st / rate +0.01 step se alag kiya -> 72/72 unique |
| 3 | 30-voice demo OOM se crash (3 ke baad) | job 27s me khatam | chunk of 5, alag process |
| 4 | bhav sirf speed+pitch se | Kokoro me neural emotion nahi | research: Prakriti/Sonify aage |

## Research (2 Jan 2027)
- Kokoro: **emotion control nahi**, sirf voice+speed (snackonai Oct 2026)
- Kokoro `speed` = per-phoneme duration scale — precise (0.7->2.5 w/s, 1.3->4.1)
- Kokoro sweet spot **100-200 tokens**; <10-20 kharab, >400 rushed
- Kokoro style 3 dims: **energy / warmth / expressiveness** (tensor interpolation, kokoro-studio)
- SSML-lite: break, emphasis (0.9x), prosody rate/pitch/volume
- **Prakriti** (Hindi, 10 voices): emotion per voice + **intensity 0..1** + speed + pitch; anger/fear subtle
- **Sonify**: 17 emotion presets, emotional arc, breath, vocal fry, pitch guard
- kokoro-lab-py: voice design sliders (pitch, brightness, pace), emotion via valence/arousal/dominance

## 72 voices — ab kaise alag hain
Har voice: `base_voice` (4 Kokoro Hindi me se) x `pitch_st` (-3..+3 + unique step) x `rate` (0.88..1.12) x `bhav` (8 bhav)
= **72/72 unique** combos (script se check).

## Aage (upgrade plan)
1. **Prakriti** model try — built-in emotion + intensity knob (10 voices, 4864 word lexicon)
2. **Sonify-style layer** — breath, micro-pause, emotional arc
3. **Viseme** lip-sync (seetal_tts/visemes.py) video ke saath
4. Per-voice **pitch calibration** (recording ke against)
5. 30-voice demo mp3 — `30-awaaz-bhav.mp3`
