# SEETAL Voice System — status (27 Dec 2026, update)

## Ho gaya (verified)
| Part | State |
|---|---|
| Avatar page (25.8 KB, live hash 066835cd) | 8/8 features: glow+image, bhav row+clips, /chat, history, mic, voice picker, sunte-raho, VAD, wake word, barge-in, lip sync, log copy, **normTTS** |
| Bhav bhasha | lexicon 8 bhav · **vistar 36 up-bhav** (intensity 0–1) · sentences 320 · vistar sentences 107 |
| Bhav clips | 8 mp3 (Prakriti Rasa_F, peak-normal 0.9) · **WER 0.171** (whisper small) · **DNSMOS 2.94** |
| Worker | `/chat` (Workers AI llama-3.3-70b) → reply **normTTS** → D1 log · upload fix: `application/javascript+module` |
| Text prep | `voice_text.py` normalize (₹/%/time/date/number/acronym) + IPU chunk (max 90) |
| VAANI (apna TTS) | teachers script (4 TTS) · **154 clips** (job chal raha) · dataset format + Hindi g2p verified (espeak hi → Kokoro vocab missing 0) |
| GPU route | `docs/VAANI-GPU-ROUTE.md` · `notebooks/vaani-kokoro-colab.ipynb` (16 cells, 16 GB config) |
| Free compute | `docs/FREE-COMPUTE-2026.md` (Colab T4, Lightning AI, Oracle 2 OCPU/12 GB) |
| Memory | cgroup limit **1.5 GB** → `--max-clips` batch + `malloc_trim` + threads=1 |
| Tests | unittest 205 OK · pytest 16 passed |

## Bacha hua
1. **VAANI model training** — Colab T4 par notebook chalana (user ka login chahiye)
2. **Teacher clips** — 154 / 10,240 (kokoro 1.5 GB limit me slow; batch 5)
3. **UTMOS** — DNSMOS use ho raha hai
4. **Worker acronym** (SBI → S B I) — page me hai, worker me nahi
5. **Phone par test** — VAD/wake word sirf Chromium fake device
6. **Live reply voice** — browser speechSynthesis (neural nahi)
7. **Chat reply neutral** — bhav sirf buttons se

## Roz ka health check (automatic)
- `scripts/voice_health.py` — 17 checks: data (lexicon/vistar/sentences/crosscheck), akshar+conjunct
  coverage, teacher clips, bhav mp3, WER/DNSMOS thresholds, avatar features, VAD tuning (200/700),
  pytest voice (16), stress 2000, notebook, docs.
- Report: `reports/voice-health.json` · abhi **22/22 pass** (27 Dec)
- GitHub Actions: `.github/workflows/voice-health.yml` — roz 02:30 UTC + push par; report commit karta hai.
