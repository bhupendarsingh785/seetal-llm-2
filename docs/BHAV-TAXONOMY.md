# Bhav (emotion) taxonomy — research + gap fix (28 Dec 2026)

## Duniya ke standard list (research)
| Model | Kitne | Kaun |
|---|---|---|
| Ekman (1972) | **6** | happiness, sadness, fear, anger, surprise, disgust |
| Ekman + Friesen (1986) | 7 | + contempt |
| Plutchik (1980) | **8** | joy, trust, fear, surprise, sadness, disgust, anger, anticipation (wheel: 8 primary + 8 advanced + 24 secondary) |
| Panksepp (1998) | 7 | SEEKING, RAGE, FEAR, LUST, CARE, PANIC/GRIEF, PLAY |
| **Navarasa** (Bharata) | **8/9** | Shringara (prem), Hasya (hansi), Karuna (shok), Raudra (krodh), Veera (utsaah), Bhayanaka (bhay), Bibhatsa (jugupsa), Adbhuta (vismay) + Shanta (shanti) |
| Hejmadi / Natyashastra study | 10 | upar ke 9 + **lajja** (shame) |

## Hamara bhav system
- **8 bhav** (VAANI data): prem, haasya, shok, krodh, utsaah, bhay, jugupsa, vismay
- **bhav-vistar**: 9 bhav + **36 up-bhav** (har up-bhav me words + phrases + intensity 0..1)
  — bhav: bhay, **chinta**, jugupsa, **khushi**, krodh, **lajja**, prem, shok, vismay

## Gap jo mila (aur fix kiya)
1. **chinta** aur **lajja** VAANI lexicon / sentences / templates me hi nahi the
   → lexicon me add (chinta 8 words, lajja 9 words + phrases)
   → `hindi_lang.py` TEMPLATES + EXTRA + DEFAULT_TOPIC me add
   → `vaani_textgen.py` TOPICS me add
   → VAANI sentences: **320 → 400** (10 bhav × 40)
2. Naam mismatch: bhav-vistar me **khushi** / VAANI me **haasya**; utsaah vistar me nahi
   → dono list jaan-bujh kar alag rakhi (VAANI = rasa naam, vistar = bhav naam)
3. **G2P nahi tha** ("har shabd ke hisaab se bolna") → `scripts/hindi_g2p.py`
   - akshar → IPA (क→k …), matra → vowel, anusvar/chandrabindu → nasal (◌̃),
     nukta letters (क़ ख़ ग़ ज़ ड़ ढ़ फ़), visarga → h
   - **schwa deletion** (aakhir ka schwa hatta)
   - tests: `tests/test_hindi_g2p.py` (8)

## Ab data me kya hai
- `data/hindi-emotion-lexicon.jsonl` — **10 bhav** × words + phrases
- `data/hindi-bhav-vistar.jsonl` — 36 up-bhav (words, phrases, intensity)
- `data/vaani-sentences.jsonl` — **400** sentences, 10 bhav × 40
- `data/vaani-vistar-sentences.jsonl` — 107 (vistar bhav)
- `data/vaani-crosscheck-sentences.jsonl` — 94 (varnmala + conjunct coverage)

## Baaki (agli baar)
- lexicon 100+ shabd per bhav (ab ~8–12)
- G2P rules deeper (schwa deletion rule position-based, nasal placement exact)
- eval harness: Whisper WER, emotion2vec, UTMOS
- Kokoro-82M fine-tune — GPU 48 GB
