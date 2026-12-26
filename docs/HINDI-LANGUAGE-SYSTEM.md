# SEETAL ka apna Hindi bhasha system — plan (27 Dec 2026)

Swag: "apna bhi to language system bana sakte hain or train bhi kar sakte hai
bilkul hindi language natural tarike se, Hindi shabdawali emotions ke hisab se,
baaki baad main karna."

Matlab: Hindi ko wrapper ki tarah nahi — apna system: varnmala → shabd → vakya →
bhav (emotion) → training. Ye file plan + shuruaat hai.

## Jo data pehle se hai (repo me)
| File | Size | Kya |
|---|---|---|
| data/hindi-varnmala.txt | 1.6 MB | akshar, matra, uccharan |
| data/hindi-bhavna.txt | 2.4 MB | 8 rasa + shadripu (bhav) |
| data/hindi-behaviour.txt | 1.2 MB | bolne ka tarika |
| data/hindi-physics-math.txt | 3.6 MB | physics/math Hindi me |
| data/hindi-sab.txt | 8.9 MB | sab mila kar |
| scripts/build_varnmala.py, build_bhavna.py, train_varnmala.py, eval_varnmala.py | — | build + train + eval |

## Naya (is turn me) — bhav ke hisab se shabdawali
- **data/hindi-emotion-lexicon.jsonl** — 8 rasa (prem, haasya, shok, krodh, utsaah,
  bhay, jugupsa, vismay): har ek ke 8-12 shabd + 3-4 vakya-phrases.
- **scripts/hindi_lang.py** — `load_lexicon()`, `words_for(emotion)`, `phrases_for(emotion)`;
  CLI: `python3 scripts/hindi_lang.py prem` · `--list`
- **tests/test_hindi_lang.py** — 4 test (8 rasa, shabd>=8, phrases>=3, Devanagari, no dupes) ✓

## 6 parat (aage ka kaam)
1. **ध्वनि / वर्णमाला** — akshar, matra, uccharan — `hindi-varnmala.txt`
2. **शब्द** — lexicon + shabdawali (emotion tag ke saath) — `hindi-emotion-lexicon.jsonl`
3. **रूप** — ling / vachan / kaal (राम → राम ने, लड़का → लड़के)
4. **वाक्य** — SOV vakya, danda (।), sambodhan
5. **भाव** — 8 rasa + 6 shadripu; ek hi baat 8 tarike se — shabdawali bhav ke hisab se
6. **प्रशिक्षण** — tokenizer + chhota model + abhyas (hard 150x, baseline 10x)

## Training loop (aage)
1. `scripts/build_*.py` se data banao (varnmala + bhav + lexicon)
2. tokenizer (ByteLevel BPE) — fertility naapo (3.68 tok/word tha)
3. model train — eval: varnmala accuracy, bhav-word hit rate, word error
4. har change ke baad `python3 -m pytest` + verify

## Agla kadam (baaki baad me)
- lexicon ko bada karo (har rasa 100+ shabd)
- `hindi_lang.py` me `sentence(emotion, topic)` — bhav ke hisab se vakya banao
- train loop me bhav-conditioned sample (emotion tag → shabd choice)
- Kokoro/Piper Hindi voice se bhav ka pitch/speed map

## Bhav se vakya (sentence generator) — 27 Dec 2026
- `scripts/hindi_lang.py` me `TEMPLATES` (per rasa 3-4 dhanche) +
  `sentence(emotion, topic=None, seed=None)` + `sentences(emotion, n, seed)`
- CLI: `python3 scripts/hindi_lang.py --sentence shok "बारिश"`
       `python3 scripts/hindi_lang.py --sentences prem 4`
- Template gender-neutral rakhe gaye (pehle "नज़दीकी बढ़ जाता है" galat tha) →
  "{topic} में {word} की झलक है।" / "{word} — यही इस बात का भाव है।" / "{phrase} — {word} के साथ।"
- `seed` se wahi vakya (deterministic) — test ke liye
- Tests: `tests/test_hindi_lang.py` 7/7 pass (8 rasa, shabd, phrases, Devanagari,
  no dupes, sentence basic, deterministic+topic, unique n)

## Bhav -> avatar ki awaaz (27 Dec 2026)
- avatar.html me naya **bhav row** (`#bhavrow`) — 8 rasa ke buttons (प्रेम, हास्य, शोक, क्रोध, उत्साह, भय, जुगुप्सा, विस्मय)
- Click -> `hindi_lang.py` ka wahi lexicon + templates JS me (BHAV object) -> vakya banta hai
  -> text box me -> `__speak(s)` (chat bypass)
- **Emotion prosody**: `window.__emoR` / `__emoP` -> speak() me `u.rate`/`u.pitch`
  prem 0.95/1.05 · haasya 1.08/1.12 · shok 0.85/0.92 · krodh 1.05/1.02 ·
  utsaah 1.10/1.12 · bhay 1.08/1.15 · jugupsa 0.95/0.95 · vismay 1.05/1.12
- Grammar fix: topic oblique ("इस बात में" — "ये बात में" galat tha) — python + JS dono me
- Verified (Chromium): 8 buttons, click -> text "इस बात में खालीपन है।", emoR 0.85, JS error 0
- Deploy: hash 5078ed32 -> deployment 6fdc5dec -> success
- Deploy trick: page gzip (7.4 KB) -> base64 9.9 KB -> execute me DecompressionStream se khola
  -> Pages upload (context bachta hai)

## Har bhav ka awaaz test (27 Dec 2026)
- Chromium: 8/8 bhav buttons click → vakya + apna rate/pitch, JS error 0
  प्रेम 0.95/1.05 · हास्य 1.08/1.12 · शोक 0.85/0.92 · क्रोध 1.05/1.02 ·
  उत्साह 1.10/1.12 · भय 1.08/1.15 · जुगुप्सा 0.95/0.95 · विस्मय 1.05/1.12
- Audio test: Piper hi_IN-rohan-medium, length_scale = 1/rate →
  8 clips → SEETAL-BHAV-AWAAZ-TEST.wav (18.2 s, 22.05 kHz)
  durations: prem 1.74 · haasya 2.12 · shok 3.15 · krodh 1.82 · utsaah 1.08 · bhay 1.79 · jugupsa 2.75 · vismay 0.95 s
- Whisper (hi) wapas: "Is bat me dulard hai | ... krod hai | ... bechani hai | Gheena ... | Sachme" → sahi ✓
- NOTE: browser speechSynthesis me pitch/rate hi control hai (asli emotion nahi) —
  emotion effect abhi prosody (rate/pitch) se hai.
