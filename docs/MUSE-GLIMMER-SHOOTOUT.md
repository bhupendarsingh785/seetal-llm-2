# Muse Glimmer shootout — kya liya, kya kaam ka (27 Dec 2026)

## 1. Tokenizer shootout (asli naap, hamare Hindi data par)
Data: vaani-sentences 320 + crosscheck 94 = **414 sentences, 2209 words, 9602 chars**

| Tokenizer | tokens | tokens/word | chars/token |
|---|---|---|---|
| Muse Glimmer (200,000 BPE + 2,048 special) | 4645 | **2.10** | 2.07 |
| hamara BPE (vocab 2000) | 6322 | 2.86 | 1.52 |

**Muse 27% kam tokens** (2.10 vs 2.86). Matlab hamara 2000-vocab tokenizer mehnga hai —
vocab badhane ka faayda naapa hua (faisla baad me, model retrain ke saath).

## 2. Liya kya (aaj hi use ho sakta)
- **Reasoning effort levels** — low / medium / high / xhigh (default xhigh) — apne prompts me
  "kitna socho" ka knob isi tarah rakh sakte hain
- **Chat format** (Muse Spark Open): reasoning effort + commentary messages + parallel tool calls
- Special tokens: 2,048 (reserved) — format ke liye
- 1,048,576-token context — hamare chhote model ke liye reference (hamara 1024 block)

## 3. Jo abhi use nahi ho sakta
- Model khud (30B) — sandbox RAM 1.5 GB vs 16–60 GB chahiye
- API — koi key nahi

## 4. Rule (user): permanently nahi rakhenge — jo bhi lena hai ab lena hai
Aaj jo liya: tokenizer + config + chat template + README (muse/ folder, repo me) —
inme se jo kaam ka hai wo docs me likh diya.

## 5. Kami bhari — kya kiya (27 Dec)
- **Reasoning effort levels** → `prompts.py` me `effort_block(level)` (low/medium/high/xhigh) +
  `prompts/system.md` v2 me line; test `test_effort_block_levels` (galat level → error)
- **Tokenizer gap naapa**: apne corpus par BPE vocab badhane ka experiment
  | vocab | tokens/word (414 sentences) |
  |---|---|
  | 2000 (abhi) | 2.83 |
  | 8000 | 2.71 |
  | 16000 | 2.66 |
  Muse (200k) = 2.10. Yani vocab 16k karne se ~6% kam tokens; Muse ka 2.10
  200k vocab + bade corpus se aata hai. Faisla: abhi tokenizer nahi badalna (model retrain
  chahiye) — naap liya, aage kaam ke liye note.
