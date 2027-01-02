# 30 Awaaz + Bhav — research aur engine (2 Jan 2027)

## Research (browser se)
| Point | Source |
|---|---|
| Kokoro me **emotion control nahi** — sirf voice + speed | snackonai (Oct 2026) |
| Kokoro ka `speed` **per-phoneme duration** scale karta hai — sabse precise control (0.7 -> 2.5 words/s, 1.3 -> 4.1) | "Directing a voice" |
| Kokoro **length sweet spot 100-200 tokens**; <10-20 kharab, >400 rushed | snackonai |
| Kokoro: **voice design sliders** (pitch, brightness, pace) + emotion via valence/arousal/dominance (pitch register/range, energy, rate) | kokoro-lab-py |
| **Style 3 dims**: energy / warmth / expressiveness (tensor interpolation) | kokoro-studio |
| **SSML-lite**: break, emphasis (0.9x), prosody rate/pitch/volume | kokoro-studio |
| **Prakriti** (Hindi, 10 voices): emotion styles per voice + **intensity 0..1**, speed, pitch; emotion moderate — sad/surprised achha, anger/fear subtle | prakriti repo |
| Kokoro Hindi: 4 voices, grade C, espeak-ng, no auto chunking | snackonai |
| **Sonify**: 17 emotion presets, emotional arc, breath, vocal fry, pitch guard | pypi |

## Hamara engine — `scripts/voice_engine.py`
- 72 voices (`data/vaani-voices.json`): id, gender, age, role, base_voice, pitch_st, rate, bhav
- **bhav prosody** (`seetal_tts/bhav.py`): 11 bhav -> (rate, pitch_st)
- speed = voice.rate x bhav.rate (intensity se mix) — Kokoro ka precise speed
- pitch = voice.pitch_st + bhav.pitch_st semitones — resample se
- **intensity 0..1** — bhav ka asar
- sentence split (। . ! ?) + bhav ke hisaab se pause (shok/chinta 0.45s, baaki 0.28s)
- peak normalize 0.85

## Kya abhi bhi kami hai (honest)
- Kokoro me neural emotion nahi — **sirf speed+pitch+pause** se bhav
- Isliye **Prakriti** (emotion + intensity built-in) ya **Sonify** (17 emotion, breath) behtar ho sakta hai
- Agla step: Prakriti model try karo (10 voices, intensity knob) + viseme lip-sync
