# VAANI — sab TTS teachers + pehla session (27 Dec 2026)

Swag: "jitne bhi TTS hain unko sabko feed karo aur apna TTS sabse advance hona chahie,
feelings/bhav/emotions sab include — pehla session, deep research ke saath."

## 1. Teachers (research — jo mile)
| TTS | Params | License | Emotion | CPU | Notes |
|---|---|---|---|---|---|
| **Prakriti v1** | 82M | Apache-2.0 | 8+ styles + intensity knob | 2.6x RT (4 thr) | Rasa_F studio voice, UTMOS 3.75 Hindi |
| **Kokoro-82M** | 82M | Apache-2.0 | nahi (voice = style vector) | fast | UTMOS 4.26 Hindi (sabse natural) |
| **Tiny Voca Indic 30M** | 29.5M | CC-BY-4.0 | 8 styles | 8x RT | 14 bhasha, chhota |
| **Piper hi_IN-rohan** | 63 MB | custom (IITM) | nahi (length_scale only) | fast | 22 kHz |
| Indic-Mio | 0.6B | — | tags <happy> etc | GPU | 44 kHz, 22 bhasha |
| Orpheus-3B-Hindi | 3B | Apache-2.0 | dual-tag (7 tones) | GPU | 52.8 h data |
| svara-TTS v1 | — | — | tags, GGUF | CPU ok | 19 bhasha |
| XTTS-v2 | 500M | CPML (NC) | reference audio se | GPU rec | 17 bhasha |
| MMS-TTS Hindi | — | CC-BY-NC | nahi | CPU | basic |

## 2. "Sabko feed karo" = teacher distillation
Har sentence ko **har teacher** se banwao → (text, emotion, teacher, audio) dataset →
student (VAANI) un sab se seekhe. Rule: **per emotion best teacher** chuno:
- naturalness: Kokoro (UTMOS 4.26)
- emotion: Prakriti (intensity knob) / Tiny Voca (8 styles)
→ student = Kokoro base + Prakriti-style emotion vectors (jaise Prakriti ne kiya)

## 3. Pehla session (yeh turn — DONE)
- `scripts/vaani_teachers.py` — 4 teachers: piper, tinyvoca, kokoro, prakriti
  - bhav→style mapping (prakriti: happy/sad/angry/fear/serious/surprised + intensity)
  - resumable (existing wav skip), manifest flush
- 4 bhav (prem, shok, krodh, vismay) × 4 teachers = **21 clips** (28.6 s)
  → `data/vaani-teacher/<teacher>/*.wav` + `manifest.jsonl`
- Compare audio: `SEETAL-TEACHERS-COMPARE.wav` (shok, 4 teachers, 11.0 s)
- Bug mila: manifest flush nahi hota tha (kill par lines gayab) → fix + files se rebuild

## 4. Aage (agli session)
1. 8 bhav × 320 sentences × 4 teachers ≈ 10,240 clips (prakriti slow ~30s/clip → 1 CPU par ~hours)
2. per-emotion teacher selection (UTMOS + emotion2vec score se)
3. eval harness: Whisper WER, emotion2vec, UTMOS
4. Kokoro-82M fine-tune (Stage 4) — GPU 48 GB
5. export: VAANI style packs per bhav + intensity 0–1
