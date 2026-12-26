# SEETAL VAANI — apna Hindi TTS (plan) · 27 Dec 2026

Swag: "Prakriti jese ye hai, vese apna permanent banate hain na, deep learning deep research karke."

## 1. Prakriti andar se kaise bana hai (research — uske docs/wiki se)
- **Network**: Kokoro-82M (StyleTTS 2 / iSTFTNet) — 82M params, 24 kHz audio
- **Text → phonemes**: normalize (Indian numbers, ₹, समय सवा/साढ़े/पौने, acronyms) →
  eSpeak + Hindi rules (schwa deletion, nukta, nasals) + 4,864-word lexicon (recording se checked)
  → Kokoro ke 178-symbol IPA set
- **Voice = 256 numbers ka style vector** (128 timbre + 128 prosody). Per emotion alag vector.
  Run time: `(1-intensity) × neutral + intensity × emotion`
- **Training pipeline (uska)**:
  - `s2_textgen`: Qwen3-32B se ~32,000 sentences (11 emotions, Hindi/Hinglish/English)
  - `s2_rasa`: AI4Bharat Rasa — 25,054 studio clips (24 kHz)
  - `s2_synth`: Maya 2 Native se har sentence 8 voices me (~41,592 clips, 54.7 h pass)
  - `s2_verify`: Whisper (words) + emotion2vec (emotion) + clipping/silence/rate checks
  - `s3_train`: StyleTTS 2 stage 1 (4×930 steps, batch 6) + stage 2 (6×530 steps, batch 4) — Kokoro-82M se
  - GPU: 1× RTX A6000 48 GB · ~15 GPU hours · ~250 GB disk · fp32
- **Limit jo unhone bhi likha**: emotion moderate (sad/surprised clear, baaki subtle)

## 2. Hamara raasta (VAANI) — stage by stage
| Stage | Kya | Machine | Status |
|---|---|---|---|
| **0** | Text data: bhav + template se sentences, emotion label | CPU | **DONE** — `scripts/vaani_textgen.py` → `data/vaani-sentences.jsonl` (320) |
| **1** | Lexicon bada karo (100+ shabd/rasa), Hinglish, numbers/₹ test | CPU | next |
| **2** | Hindi G2P: letter→sound rules (schwa, nukta, anusvar) + lexicon | CPU | next |
| **3** | Eval harness: WER/CER (whisper), emotion match (emotion2vec), UTMOS | CPU | next |
| **4** | Kokoro-82M fine-tune (StyleTTS2 stage1+2) | **GPU 48 GB** (~15 h) | rukā hua — GPU chahiye |
| **5** | Export: style packs per bhav + pakriti-style `tts.py` | CPU | next |

## 3. Jo pehle se hai (hamare paas)
- `data/hindi-emotion-lexicon.jsonl` — 8 rasa (shabd + phrases)
- `scripts/hindi_lang.py` — bhav se vakya (templates, seed)
- `data/vaani-sentences.jsonl` — 320 labelled sentences (8 bhav × 40) — is turn ka naya
- `data/hindi-*.txt` — 17.7 MB Hindi text (varnmala, bhavna, behaviour, physics)

## 4. Kya chahiye (baad me)
- GPU (RTX A6000 48 GB ya A100) ~15 ghante — Kaggle/HF/Colab
- Rasa dataset access (AI4Bharat, CC-BY-4.0) — HF par "Agree and access"
- ~250 GB disk
- apna: Qwen-type sentence generator (ya hamara hi textgen) + apna voice

## 5. Acceptance (kab "ban gaya" bolenge)
- WER/CER Whisper large-v3 se naapa (Hindi) — target < 5%
- emotion match emotion2vec se — target > 60% (8 rasa)
- UTMOS naturalness — target > 3.8
- ek hi voice, 8 bhav, intensity knob 0–1
