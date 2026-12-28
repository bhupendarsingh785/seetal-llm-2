# Awaaz me bhav, ichchha aur sambandh (28 Dec 2026)

Swag: "audio me bhav aur feelings emotions har shabd ke hisaab se — aur ichchha
matlab Bharat me alag-alag tarike ki bhavnayein ichchhayen, shabdon ke matlab ke
hisaab se — kam-vasna, krodh, aur bhi bahut; aur kaise baat kahi jaati hai —
ladki se kis baat karte hain, dost se — har chij."

## 1. `data/hindi-bhav-ichchha.jsonl` — 15 bhav/ichchha
Shadripu (6): **kaam** (ichchha), **krodh**, **lobh**, **moh**, **ahankar**, **matsarya**
Sadbhav (9): daya, vatsalya, bhakti, viraha, utsukta, santosh, nirasha, ghrina, vishwas

Har row me: bhav, bhav_hi, english, shreni (shadripu/sadbhav), words, phrases,
sentences (2), **kaise_bolo** {rate, pitch, pause}.

## 2. `data/hindi-sambandh.jsonl` — 12 sambandh
dost, premika, maa, pita, bhai, behen, shikshak, bachcha, bujurg, padosi, dushman, ajnabi

Har row me: sambandh, words, tum_aap (तू/तुम/आप), rate, tone, example sentence.

**Niyam:** sambandh se तू/तुम/आप badalta hai — bachcha/bhai → तू, dost/premika → तुम,
bujurg/shikshak/ajnabi → आप.

## 3. Audio me kaise lagta hai
- rate → TTS speed (0.85–1.15)
- pitch → F0 (semitone shift)
- pause → IPU chunk ke beech silence
- bhav → style vector / intensity

## 4. Ye data kahan jaata hai
- `data/vaani-sentences.jsonl` (400) — 10 bhav × 40
- `data/hindi-bhav-vistar.jsonl` — 36 up-bhav
- `data/hindi-bhav-ichchha.jsonl` — 15 bhav/ichchha (naya)
- `data/hindi-sambandh.jsonl` — 12 sambandh (naya)
- `data/hindi-emotion-lexicon.jsonl` — 10 bhav ke shabd + phrases
