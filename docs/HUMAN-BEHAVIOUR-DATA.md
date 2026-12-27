# Human behaviour + voice data — kya chahiye, kahan se (27 Dec 2026)

## Sach (coverage check)
`av_collect.py coverage` → taxonomy 45 items, manifest 52 clips, **matched 0** — 45/45 gaps.
Yani abhi hum keh nahi sakte ki "aurat/baccha/buddha kaise bolta hai".

## Taxonomy (data/audio-video/behaviour-taxonomy.jsonl, 45 items)
- age: baccha 5-12 · teen 13-19 · adult 20-45 · middle 45-60 · buddha 60+
- gender: aurat · aadmi · mixed
- bhav (8): prem · haasya · shok · krodh · utsaah · bhay · jugupsa · vismay
- style: normal · dheema · tez · fusaar · chilla · sawal · hansna · saans
- region: 11 (hindi belt, punjabi, marathi, bengali, tamil, telugu, kannada, malayalam, gujarati, odia, urdu)
- context: ghar · bazaar · school · office · hospital · khet · sadak · gaadi · shaadi · khel

## Sources (open corpora — research se)
| Corpus | Audio | Transcribed | Speakers | Coverage |
|---|---|---|---|---|
| Vaani (IISc/ARTPARK) | 31,255 h | ~2,043 h | ~156,000 | 165 districts, 106 languages |
| IndicVoices (AI4Bharat) | 23,700 h | 1,639 h | 51,000 | 22 languages |
| IndicVoices-R | 1,704 h | all | 10,496 | studio, 22 languages |
TTS (variety ke liye): IndicF5 (zero-shot cloning), Indic Parler-TTS (69 named voices),
AI4Bharat Indic-TTS, Maya 2 Native (20 voices), Svara TTS v1 (12 emotion tags).

## Rule (research)
Ek TTS model se synthetic data mat banao — har model ka apna fingerprint. 3-4 model mix karo
(hamne piper + tinyvoca + kokoro + prakriti kiya).

## Collection plan (aage)
1. Har taxonomy cell ke liye 20 clip (45 × 20 = 900 clips target)
2. Har clip: age/gender/bhav/style/region/context label + sha256 + duration
3. Asli (human-recorded) pehle — synthetic baad me
4. Licence: open (CC-BY / Apache / MIT) hi — unknown wale flag rahenge

## Ab ka status
- 52 clips: 38 video + 3 audio (user upload) + 11 SFX (workspace) — inme se kisi ka bhi
  age/gender/bhav label nahi hai → coverage 0.
