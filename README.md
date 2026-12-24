# seetal-llm-2

SEETAL-LLM ka **v2** — PyTorch-native multilingual (Hindi / Hinglish) language model.

v1 = [`seetal-llm`](https://github.com/bhupendarsingh785/seetal-llm) (NumPy reference).
v2 = yeh — PyTorch, RoPE + GQA + SwiGLU + KV cache.

**Dono jude hue hain** — `seetal_llm_2/bridge.py` v1 ke weights se v2 "grow"
karta hai (zero-padding, function-preserving). Dekho `docs/LINEAGE.md`.

## Kya hai

| | |
|---|---|
| model | `seetal_llm_2/model.py` — RMSNorm · RoPE · GQA · SwiGLU · KV cache |
| tokenizer | `seetal_llm_2/tokenizer.py` — ByteLevel BPE (HuggingFace `tokenizers`) |
| train | `seetal_llm_2/train.py` — AdamW · warmup+cosine · grad clip · val loss |
| bridge | `seetal_llm_2/bridge.py` — v1 → v2 model growth |
| data | `scripts/build_corpus.py` — HuggingFace open datasets |

## Chalane ka tarika

```bash
# corpus (HuggingFace open data -> clean -> document-level split)
python3 scripts/build_corpus.py

# train
python3 scripts/train.py --steps 3000

# tests
python3 -m unittest discover -s tests
```

## Data (open, license ke saath)

| dataset | license | kitna |
|---|---|---|
| `mgks/hindi-text-corpus-24M-cleaned` (sample) | CC BY-NC 4.0 | 8,029 docs |
| `findnitai/english-to-hinglish` | Apache-2.0 | 60,000 sentences |

`data/corpus-open.txt` 6.26 MB (53,389 docs) · `corpus-open-val.txt` 718 KB.
**Data git me nahi** — gitignored.

## Honest note

Chhota model (847k params), chhota corpus (1.78M tokens) — **baseline hai,
competence ka saboot nahi**. v1 se 2.2x bada aur PyTorch-native.
