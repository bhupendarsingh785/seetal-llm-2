# Training gap — hamara data vs zaroorat vs Sarvam (29 Dec 2026)

Naapa hua (tokenizer se): bundle 10,696,494 chars -> **4,623,312 tokens** (vocab 2000)

| model | params | Chinchilla 20 tok/param | hamare paas | kitna kam |
|---|---|---|---|---|
| mid | 4.64M | 93M tok | 4.62M | **20x** |
| big | 13.75M | 275M tok | 4.62M | **59x** |
| large | 35.25M | 705M tok | 4.62M | **152x** |
| xl | 102.2M | 2,045M tok | 4.62M | **442x** |
| xxl | 285.2M | 5,704M tok | 4.62M | **1,234x** |

Sarvam-2B: 4T tokens / 2B params = 2000 tok/param · hamara mid: **1.0 tok/param**
Sarvam-105B: 12T tokens

## Matlab
- Abhi big (13.75M) ko Chinchilla-level ke liye **~275M tokens** chahiye → hamare 4.62M se **59x zyada**.
- 20,000 steps x batch 32 x block 256 = **164M tokens** dekhe (ek epoch me data repeat hota hai)
  → isliye val_ce 2.53 par ruka hai.
- Data 10x-60x badhane ka raasta: Hindi corpora (Vaani/IndicVoices text, wiki, news, books, code),
  apne data + teacher-generated + open datasets — 50M-300M tokens target.

## Kitna train baaki (steps)
| model | steps (batch 32, block 256) | tokens | ~T4 time |
|---|---|---|---|
| big | 20,000 | 164M | ~2-3 h (queue me) |
| big (chinchilla) | ~33,000 | 275M | ~4 h |
| large | ~86,000 | 705M | ~12+ h |
