# Bada model — world research aur hamara ladder (29 Dec 2026)

## World (research)
| Model | Params | Layers / dim | Context | Notes |
|---|---|---|---|---|
| Sarvam-2B | 2B | 28L, hidden 2048, 16 heads, 8 kv | 8,192 | 4T tokens (2T Indic), fertility 1.4-2.1 |
| Sarvam-30B | 32B total, 2.4B active | MoE 128 experts, GQA | 65K | reasoning model, from scratch, IndiaAI compute |
| Sarvam-105B | 106B total, 10.3B active | MoE 128 experts, MLA | 128K | 12T tokens, Apache 2.0 |
| (reference) GPT-6 / Claude 5.5 / Gemini 4 | — | — | 1M+ | text+image(+video/audio) |

## Hamara ladder (seetal-llm v3 sizes)
| size | params | dim/layers | T4 16GB par? |
|---|---|---|---|
| mid | 4.64M | 256 / 6 | haan (chal chuka) |
| big | 13.75M | 384 / 8 | haan (queue me) |
| big-moe | 79.8M | 384 / 8 MoE 8 experts | halka batch |
| large | 35.2M | 512 / 12 | haan (slow) |
| xl | 102.2M | 768 / 16 | mushkil (batch 4-8) |
| xxl | 285.2M | 1024 / 24 | nahi — H100/A100 chahiye |

## Farq (sach)
- Sarvam-2B = 2,000M params; hamara big = 13.75M → **145x chhota**.
- Sarvam-2B = 4 trillion tokens; hamara bundle = ~40M tokens (156k lines) → **100,000x kam**.
- Sarvam-30B/105B = MoE 128 experts + MLA; hamara MoE = 4-8 experts.
- Toh 30B/105B level ke liye: IndiaAI / AIRAWAT / A100-H100 compute + 1T+ token data chahiye.
- Kaggle T4 (16GB, 30h/week) par practical: big (13.8M) → large (35M) → big-moe (80M).

## Agla kadam
1. big (13.8M, block 256, SFT) — queue me
2. large (35M, block 256) — 1-2 din ka run
3. big-moe (80M) — batch 4-8
4. Data: 1M+ lines chahiye (abhi 156k)
5. 30B level: IndiaAI compute portal + 100B+ tokens
