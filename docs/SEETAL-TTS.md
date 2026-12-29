# SeetalTTS — apna TTS model (28-29 Dec 2026)

Swag: "kisi ke upar depend nahi rahana" — Kokoro fine-tune sirf stepping stone.
Ye hamara apna TTS hai: apna phoneme vocab, apna model, apna training loop.

## Pipeline
```
text -> scripts/hindi_g2p.py -> phoneme ids (43 vocab)
     -> SeetalTTS: phoneme encoder -> duration -> expand -> mel decoder -> (T, 80) log-mel
     -> audio.griffin_lim() -> wav (24 kHz)
```

## Files
- `seetal_tts/phonemes.py` — vocab (43: pad + 42 IPA chars), text_to_ids
- `seetal_tts/audio.py` — load_wav, stft, mel_filterbank, log_mel, griffin_lim
- `seetal_tts/model.py` — SeetalTTS (272,977 params: emb 64, 2+2 transformer layers, dur head, mel head)
- `seetal_tts/train.py` — trainer (data/vaani-dataset, L1 mel loss + duration)
- `tests/test_seetal_tts.py` — 10 tests

## Chalane ka tarika
```
python3 -m seetal_tts.train --steps 3 --batch 2 --limit 4    # smoke (CPU, ~2s)
python3 -m seetal_tts.train --steps 2000 --batch 8           # asli training (GPU)
```

## Abhi ka halat
- Model: 272,977 params, CPU smoke training chal gaya (loss 4.37 -> 4.30, 3 steps)
- Data: data/vaani-dataset (640 clips, 24 kHz) — teacher clips (piper/tinyvoca/kokoro)
- Aage: asli GPU training (2-8k steps), quality eval (WER/UTMOS/band deviation),
  asli insan ki recordings se data badhana

## Bhav conditioning + jugaad (29 Dec 2026)
- `seetal_tts/bhav.py` — 11 bhav (neutral, prem, haasya, shok, krodh, utsaah, bhay, jugupsa,
  vismay, chinta, lajja) · `PROSODY` (rate, pitch_st) · `EXPRESSION` (brow, eye, mouth, hand)
- Model me **bhav embedding** (273,681 params) — phoneme embedding ke saath jodta hai
- Dataset me `emotion` column (640 rows) — `vaani_dataset.py` se
- `seetal_tts/visemes.py` — phoneme → viseme (lip-sync ke liye: A, E, I, O, U, M, F, T, K, S, R, N, H, rest)
- Tests: 15 (seetal_tts) → total 304

## Hindi shabdawali (29 Dec 2026)
- `data/hindi-shabdawali.jsonl` — **1,035 shabd** (word -> phoneme), hamare emotion lexicon,
  bhav-vistar, vaani sentences, bhav-gehrai, vatavaran se
- `seetal_tts/shabdawali.py` — word-level lookup (`load`, `lookup`)
- `phonemes.text_to_phonemes` ab **pehle shabdawali** dekhta hai, phir g2p fallback

## Uchcharan — swar, matra, niyam (29 Dec 2026)
- `data/hindi-swar-uchcharan.jsonl` — 11 swar: IPA, lambai (छोटा/लंबा), **kaise bolo** (muh, hoth, jeebh), udaharan
- `data/hindi-matra-uchcharan.jsonl` — 14 matra: kya badalti hai, jaise, udaharan
- `data/hindi-uchcharan-niyam.jsonl` — 12 niyam: halant, anusvara, chandrabindu, nukta, sanyukt akshar, ant ka 'a', dirgh swar, ह, ड़, व, य, श/ष/स
- `seetal_tts/uchcharan.py` — `describe(word)` (akshar -> swar, matra, kaise bolo), `ipa(word)`, `rules()`
