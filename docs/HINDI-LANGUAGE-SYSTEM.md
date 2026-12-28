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
- **data/hindi-emotion-lexicon.jsonl** — 10 bhav (prem, haasya, shok, krodh, utsaah,
  bhay, jugupsa, vismay + chinta, lajja — 28 Dec): har ek ke 8-12 shabd + 3-4 vakya-phrases.
- **scripts/hindi_lang.py** — `load_lexicon()`, `words_for(emotion)`, `phrases_for(emotion)`;
  CLI: `python3 scripts/hindi_lang.py prem` · `--list`
- **tests/test_hindi_lang.py** — 7 test (10 bhav, shabd>=8, phrases>=3, Devanagari, no dupes) ✓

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

## Asli emotion wala TTS (27 Dec 2026)
- Research: **Tiny Voca Indic 30M** (RL10x/tiny-voca-indic-30m) — 29.5M params, 14 Indian
  languages, 1 female voice per language, **8 speaking styles**: neutral, conv, happy, sad,
  anger, fear, surprise, disgust. CPU: 8x realtime (1.62 s audio in 0.22 s).
  Doosre options: prakriti (82M, emotion + intensity, Apache-2.0), Indic-Mio (0.6B),
  Orpheus-3B-Hindi, svara-TTS (19 langs).
- Sandbox test: clone → pip install -r requirements → download_models.py (118 MB pt) →
  `python3 speak.py "..." --voice hi --style happy --out x.wav` → **PASS**
- 8 bhav clips: prem→conv · haasya→happy · shok→sad · krodh→anger · utsaah→happy ·
  bhay→fear · jugupsa→disgust · vismay→surprise
  → mp3 48kbps (5.7–17.2 KB each, total 108 KB) → `web/bhav/<emotion>.mp3`
- Avatar: bhav button → text = clip ka vakya → Audio(raw github URL) play →
  fail ho to purana `__speak()` (browser TTS prosody) fallback.
  Naya button "🎲 नया वाक्य" → random sentence via browser TTS.
- Delivery: `SEETAL-BHAV-ASLI-AWAAZ.wav` (17.2 s, 24 kHz) — 8 styles ek file me.
- Deploy: hash e38a4812 → deployment 6e408900 → success.
- **Limitation (sach):** Tiny Voca browser me nahi chalta (Python/CPU model) —
  isliye avatar me pre-generated clips hain. Live reply ke liye server chahiye
  (Worker par Hindi TTS nahi; Workers AI TTS sirf English/Spanish).

## Prakriti (82M) — zyada natural + emotion (27 Dec 2026)
Swag: "kamjori, natural TTS nahi, bhav vyakt nahi" → research: **prakriti**
(github anand34577/prakriti, Apache-2.0, 82M, 10 voices, emotion styles + intensity knob).
- Sandbox: `pip install git+https://github.com/anand34577/prakriti.git` → espeak via
  espeakng-loader (PHONEMIZER_ESPEAK_LIBRARY) → `Prakriti.from_pretrained()` (~360 MB) →
  `synthesize(text, voice="Rasa_F", emotion="happy", intensity=0.8)` → PASS (3.87 s)
- Rasa_F (studio voice) emotions: neutral, angry, fear, happy, sad, serious, surprised
- 8 bhav mapping: prem→happy(0.45) · haasya→happy(0.95) · shok→sad(0.9) · krodh→angry(0.9) ·
  utsaah→happy(1.0) · bhay→fear(0.9) · jugupsa→serious(0.8) · vismay→surprised(0.9)
- Measured: dur 1.12–2.65 s · f0 209–261 Hz · sab same voice (Rasa_F) → voice identity consistent
- Whisper: "अस बात मे बूलार है" / "sis ki yeh hi is baat ka bhaav hai" → sahi
- `web/bhav/*.mp3` (64 kbps, 152 KB total) replace kiye — avatar me wahi URLs, page same
- Delivery: `SEETAL-BHAV-PRAKRITI.wav` (18.9 s)
- Sach: prakriti khud kehta hai "emotion is moderate" — sad/surprised clear, baaki subtle.
  Agla: Indic-Mio (0.6B, 44 kHz, 22 bhasha) ya Orpheus-3B-Hindi (GPU chahiye).

## Bhav ka vistaar — up-bhav + shabd + intensity (27 Dec 2026)
Swag: "gussa ke kai prakar, khushi ke prakar — har tarah ki details, bhav ke hisab se shabdon ke hisab se."

- **data/hindi-bhav-vistar.jsonl** — 36 up-bhav, 9 bhav:
  - krodh: चिढ़ (0.4) · रोष (0.6) · जलन (0.5) · तमतमाहट (0.8) · दबा गुस्सा (0.7) · प्रतिशोध (0.9)
  - khushi: हर्ष (0.8) · संतोष (0.5) · उत्साह (0.7) · गर्व (0.6) · कृतज्ञता (0.6) · हल्की मुस्कान (0.3)
  - bhay: सहम (0.6) · घबराहट (0.7) · आतंक (0.9) · शंका (0.4) · अधीरता (0.5)
  - shok: उदासी (0.5) · विषाद (0.7) · निराशा (0.7) · पछतावा (0.6) · अकेलापन (0.5)
  - prem: स्नेह · ममता · करुणा · श्रद्धा · आसक्ति
  - vismay: आश्चर्य · चमत्कार · jugupsa: घृणा · अरुचि · तिरस्कार
  - lajja (नया): शर्म · झिझक · chinta (नया): फ़िक्र · घबराना
- har up-bhav: words (4–6) + phrases (2) + **intensity 0–1**
- `scripts/bhav_vistar.py` — `--list`, `<bhav>`, `--gen`
- **data/vaani-vistar-sentences.jsonl** — 107 sentences (upbhav + intensity label) → VAANI training data
- `tests/test_bhav_vistar.py` — 3/3 pass

## Voice system stress test + fixes (27 Dec 2026)
- `scripts/voice_stress_test.py --n 5000` → **5167 checks, 0 fail**
  (5000 random sentences: ending, placeholder, double-space, lex-word, punct;
   vistar sentences; prosody range; lexicon dupes; intensity range)
- Audio check (ffmpeg decode): 8 bhav mp3 — pehle peak 0.33–0.45 (quiet) →
  **peak-normalize 0.9** → rms 0.11–0.15
- Templates: har bhav me 2 naye dhanche (`EXTRA`) → variety badhi (16 naye)
- Chromium: 300 clicks (9 buttons loop) → 0 JS error, 0 bad text
- Full suite: 205 OK · pytest (hindi+vistar+vaani) 12 passed

## WER / UTMOS (DNSMOS) measurement — 27 Dec 2026
- `scripts/voice_metrics.py` → `reports/voice-metrics.json`
- WER/CER: whisper **small** (base Hindi me galat sunta hai — base se mean WER 1.32 aaya,
  small se 0.17). CER char-level, WER word-level (edit distance).
- UTMOS: pip utmos / speechmos (utmos nahi) → **DNSMOS P.835** (speechmos.dnsmos, 16 kHz)
  ovrl/sig/bak/p808. (UTMOSv2 install ne transformers 5.27 + torchvision tod diya →
  torchvision 0.29.2+cpu force-reinstall se theek)
- Pehla run: mean WER 0.296 — utsaah clip ("बढ़ते रहो!") WER 1.0 (whisper ne "बर्दितेर रोग" suna)
  → naya vakya "इस काम में जोश है।" (WER 0.0) → page CLIPS + mp3 update → deploy 69956b53
- Final: **mean WER 0.171** · CER ~0.0–0.37 · DNSMOS ovrl mean **2.94** (sig 3.0–3.4)

## Voice text prep — normalization + IPU chunk (27 Dec 2026, research-based)
- Research: Voice-First Nation (Interspeech 2026) — numerals/acronyms ko verbalize karo;
  IPU-based TTS (arXiv:2409.11915) — lambe vaakya tukdo me → prosody better, repetition kam;
  Hindi prosodic boundary (ACL 2026) — 42.6% boundaries me punctuation nahi hota.
- `scripts/voice_text.py`:
  - `normalize()`: date (15/08/2025 → पंद्रह अगस्त दो हज़ार पच्चीस), time (5:30 → साढ़े पाँच,
    5:45 → पौने छह), ₹ (→ रुपये), % (→ प्रतिशत), numbers (Indian लाख/करोड़), acronym (SBI → S B I)
  - `number_words()`: poora Hindi 0–99 table (25 पच्चीस, 47 सैंतालीस, 99 निन्यानवे)
  - `chunk(max_len=90)`: sentence → comma/— par IPU tod
- `tests/test_voice_text.py` 4 pass

## Normalize avatar me (27 Dec 2026)
- `web/avatar.html` me `__normTTS()` — speak() se pehle: date, time (साढ़े/सवा/पौने), ₹→रुपये,
  %→प्रतिशत, numbers (Hindi 0–99 table), acronym → S B I. (Chromium test: "25 log, 5:30 par, ₹500"
  → "पच्चीस log, साढ़े पाँच par, पाँच सौ रुपये" ✓). Git me commit (a29ba9d).
- **Pages deploy ruk gaya**: gzip base64 (11,884 chars) paste me 1 char missing → atob fail (11883/11884).
  (Page change repo me hai, deploy baad me.)
- **Worker /chat me normalize live** (turant asar): reply par `__normTTS` → probe7:
  "Rs एक लाख पचास हज़ार ka बारह प्रतिशत discount, साढ़े पाँच par, पंद्रह अगस्त दो हज़ार पच्चीस ko SBI se." ✓
- **Bug mila (worker upload)**: PUT workers/scripts multipart me file part ka content-type
  `application/javascript+module` hona chahiye — `application/javascript` se "Unexpected token 'export'".
  (metadata part Blob application/json.)
