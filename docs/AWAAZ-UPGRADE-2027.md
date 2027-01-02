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

## 30 khaas character profiles — `scripts/voice_profiles.py`
Research (voxbooster, aiscaryvoice, sonusgearflow, 2 Jan 2027):
- sirf pitch badalna = "sped-down tape" artifact -> **formant bhi shift karo** (demon 0.75-0.85x)
- Demon: -7 st, slow, dark reverb 20%, octave-down copy -14 dB
- Ghost: +2 st, bahut slow, breathy, long hall 40% wet
- Whisper: -2 st, slow, close-mic
- Gremlin: +3..5 st, tez
- Shout: +2..3 st, rate +15%
- Calm scary: dheemi, ruki hui, pause — chillaana nahi
- pitch -9 st + formant +1..+3 st -> samajh me aata hai

Profiles (30): raakshas, bhoot, phusphus, senapati, cheekh, dahaad, buzurg, baccha, chhota_gremlin,
khatarnak, ghabrahat, dukh, gussa, hasna, prem, sherni, jadu, yoddha, sant, majdoor, dara_hua,
shant, tez, dhimi, cheekh_dar, gambhir, chhota, bhaari, halki, khiladi

Har profile: pitch_st, formant ratio, rate, reverb wet, breath, octave layer.
**Profile (timbre) x bhav (emotion) = 30 x 11 = 330 combinations** — har kirdaar har bhav bol sakta hai.
