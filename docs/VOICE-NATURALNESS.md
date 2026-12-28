# Awaaz ki naturalness — Sarvam-level (28 Dec 2026)

Swag: "jitni ho sake naturality ho — jaise Sarvam natural deta hai."

## Targets (kab "natural" bolenge)
| Metric | Target | Kaise naapa |
|---|---|---|
| UTMOS (naturalness) | **≥ 3.8** | speechmos (agar hai) |
| WER (Hindi) | **< 5%** | Whisper (faster-whisper) |
| Emotion match | **> 60%** | emotion2vec |
| Spectral band deviation | **< 0.05** | `vaani_eval.naturalness()` |
| F0 variation | **2–5 semitones std** | autocorrelation F0 |
| Silence ratio | **0.15–0.30** | frame RMS |

**Human spectral target** (0–8 kHz): 0–300 Hz 15% · 300–1k 30% · 1–3k 30% · 3–6k 15% · 6–8k 10%

## Abhi naapa (data/vaani-dataset, 640 clips)
- dur_mean **4.4 s** · rms_db_mean **-18.9** · silence_ratio_mean **0.36** · clip 0.0
- **band_deviation_mean 0.229** → human se door (bada gap)
- f0_median 233.6 Hz · f0_semitones_std **4.74** (theek, natural range me)
- UTMOS/WER/emotion: **skipped** (library nahi) — sach likha hai report me

**Matlab:** naturalness abhi kamzor hai — spectral balance human target se 0.23 door.

## Naturalness ke liye kya karna hai
1. **Teacher**: Kokoro-82M (UTMOS 4.26 Hindi, sabse natural) + Prakriti (bhav, intensity) —
   piper/tinyvoca robotic hain (band deviation unhi se aata hai).
2. **EQ** (research se): highpass=110, lowshelf 250 Hz −12 dB, eq 2400 Hz +13 dB, eq 5500 Hz +8 dB
   → human band share ke kareeb laata hai.
3. **Prosody**: pause structure (IPU chunk, 90 char), sentence-final lengthening,
   pitch variation 2–5 semitones, bhav ke hisaab se rate 0.85–1.15.
4. **Data**: 1000+ clips best (ab 640) — 8 bhav × 3 teachers; har bhav ka alag style vector.
5. **Text front-end**: normalize (₹/%/time/date/number/acronym) + IPU chunk (`voice_text.py`).
6. **Fine-tune**: Kokoro-82M (StyleTTS2 stage1+2) — GPU 48 GB, ~15 h;
   16 GB config: stage2.batch_size=1, joint_epoch=99, max_len=180.
7. **Eval har badlav ke baad**: `python3 scripts/vaani_eval.py --wer` → report.

## Files (is turn ke naye)
- `scripts/vaani_dataset.py` — Kokoro fine-tune dataset (24 kHz mono + train.csv + meta.json)
- `scripts/vaani_eval.py` — basic + naturalness metrics + WER/emotion/UTMOS slots
- `scripts/vaani_train.py` — readiness check + plan + launch
- `scripts/vaani_voices.py` + `data/vaani-voices.json` — **48 character voices** (18 f, 30 m)
- `tests/test_vaani_pipeline.py` — 13 tests
