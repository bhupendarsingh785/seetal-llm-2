# SEETAL Voice System — status audit (27 Dec 2026)

## Bana hua (verified)
| Part | State |
|---|---|
| Avatar page (web/avatar.html, 25.8 KB) | 14 features: glow+image, bhav row (8) + clips, chat (/chat), history (localStorage), mic, voice picker, chat toggle, "sunte raho", VAD (Web Audio RMS), wake word "SEETAL", barge-in, lip sync (mouth), log copy, normTTS |
| Hindi bhasha | lexicon 8 bhav · vistar 36 up-bhav (intensity) · sentences 320 + 107 |
| Bhav clips | 8 mp3 (Prakriti Rasa_F, peak-normal 0.9, 64 kbps) |
| Metrics | WER 0.171 (whisper small) · CER 0–0.37 · DNSMOS ovrl 2.94 (sig 3.0–3.4) |
| Worker | /chat → Workers AI llama-3.3-70b → reply normalized (normTTS) → D1 log |
| Text prep | voice_text.py: normalize (₹/%/time/date/number/acronym) + IPU chunk |
| VAANI (apna TTS) | plan + teachers 21 clips (4 bhav × 4 TTS) + dataset builders |
| Tests | unittest 205 OK · pytest: hindi 7, vistar 3, vaani 2, voice_text 4 |
| Deploy | Pages hash 066835cd (deployment dd3467c1) · Worker live |

## Bacha hua (gaps — sach)
1. **VAANI model training (bada gap)** — GPU 48 GB chahiye (~15 h). Abhi sirf data + plan.
2. **Teacher clips adhoore** — 21 / ~10,240 (8 bhav × 320 sentences × 4 teachers).
3. **UTMOS** nahi (pip utmos fail; DNSMOS use kiya) — UTMOSv2 torchvision conflict.
4. **Worker acronym** (SBI → S B I) — page me hai, worker me nahi.
5. **Phone par test** — VAD/wake word sirf Chromium fake-device par test hue.
6. **Live replies ki awaaz** — browser speechSynthesis (neural nahi); bhav clips hi neural.
7. **Bhav → chat reply ka emotion** — reply neutral tone me; bhav sirf buttons se.

## Score (rough)
- Avatar + bhasha + clips + metrics + worker: **advanced (working)**
- Apna neural TTS (VAANI): **data ready, model nahi** — yehi sabse bada bacha kaam
