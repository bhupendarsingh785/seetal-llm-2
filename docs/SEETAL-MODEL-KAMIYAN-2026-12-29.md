# Seetal models — kamiyan (audit, 29 Dec 2026)

## 1. Text model (seetal-llm v3, reports/kaggle-mid-model.pt)
| # | Kami | Naap |
|---|---|---|
| 1 | Bahut chhota model | 4,644,480 params (dim 256, 6 layers) |
| 2 | Context bahut chhota | max_seq_len 128 tokens (~40 shabd) |
| 3 | Vocab chhota | 2000 BPE; fertility 3.68 tok/word |
| 4 | Training kam | 20,000 steps, val_ce 2.5345, val_ppl 12.61 (abhi bahut high) |
| 5 | Generation bakwaas | "नमस्ते के लिए जीना केवल फ़ोटो को साफ़ ल..." — sawal ka jawab nahi deta |
| 6 | **SFT/instruction tuning nahi** | sirf next-token pretraining; chat format nahi |
| 7 | RLHF/DPO/GRPO nahi | preference/reasoning training nahi |
| 8 | MoE 4 experts, loops 1 | expert routing untrained-scale |
| 9 | Multimodal nahi | text only (image/audio nahi) |
| 10 | Tools/agent use nahi | function calling nahi sikha |
| 11 | Eval harness nahi | koi benchmark (perplexity ke alawa) nahi |

## 2. Awaaz (seetal_tts — apna TTS)
| # | Kami | Naap |
|---|---|---|
| 12 | Model chhota | 273,681 params |
| 13 | Training sirf smoke | 3 steps CPU (loss 4.37→4.30) — asli training nahi hui |
| 14 | Vocoder approximate | Griffin-Lim (16 iters) — neural vocoder nahi |
| 15 | Mel loss L1 only | adversarial/GAN loss nahi |
| 16 | Data synthetic | 640 teacher clips (piper/tinyvoca/kokoro), asli insan ki recording nahi |
| 17 | Eval nahi | WER/UTMOS/band-deviation abhi measure nahi |

## 3. VAANI (Kokoro fine-tune, stepping stone)
| # | Kami |
|---|---|
| 18 | Queue me — abhi complete nahi (stage 2 chal raha) |
| 19 | Doosre ke weights (Kokoro) — apna model ban raha hai (seetal_tts) |

## 4. Data
| # | Kami |
|---|---|
| 20 | Bundle 156,245 lines — bade model ke hisaab se bahut kam |
| 21 | Hindi shabdawali 1,035 shabd — poora Hindi lexicon nahi (~100k+ shabd) |
| 22 | Bhav/uchcharan data 10-30 entries per file — chhota |

## 5. Kya chahiye (agla kaam)
1. **SFT** — sawal-jawab / instruction data (Hindi) → model jawab dena seekhe
2. **Bada model** — dim 512-768, 12-24 layers, max_seq 512-1024, vocab 8000+
3. **Zyada steps** — 100k-500k steps (ya LR schedule + bada data)
4. **seetal_tts asli training** — GPU par 2-8k steps, neural vocoder
5. **Asli insan ki recordings** — apni awaaz, 10-30 min
6. **Eval harness** — perplexity + WER + UTMOS + bhav accuracy
7. **Data scale** — bundle 1M+ lines, shabdawali 50k+ shabd

## Upgrade (29 Dec 2026)
- **SFT data**: `data/hindi-sft.jsonl` — 401 sawal-jawab pairs (bhav-gehrai, ras-bhav,
  bhav-ichchha, vatavaran, swar, matra, niyam, shabdawali) → `kaggle/data-dataset/hindi-sft.jsonl`
- **SFT stage** in `kaggle/seetal_train_gpu.py`: `--sft --sft-steps 1500 --sft-lr 1e-4`
  (format: "प्रश्न: …\nउत्तर: …\n\n")
- **Bada model**: `--size big` (dim 384, 8 layers, ~13.8M params) + `--block 256` (seq 256)

## VAANI upgrade (research ke saath, 29 Dec 2026)
Research: more data > more epochs (3x corpus -> +0.07 similarity, 12k clips); max_len 400 (5s)
prosody ke liye zaroori; GAN on (joint_epoch 1) naturalness deta hai; save every epoch.
- Dataset: `--min-dur 1.5` -> 640 -> **1,120 clips** (2,845 s)
- config: stage2 max_len 180 -> **400**; batch 2; joint_epoch 99 -> **1** (GAN on);
  save_freq 1; lambda_slm 0.2; lambda_diff 1.0; lambda_sty 1.0; stage1 max_len 400

## Probe (29 Dec) — kya abhi sahi nahi
- SFT probe: 12 sawal → **0/12 sahi** (model SFT se pehle jawab nahi deta) — SFT run ke baad dobara naapna hai
- System modules: 17/17 import OK · scripts compile OK · tests 319 passed · ledger 84 rows 0 issues
- Checklist: 75 items (46 content + 29 system: modules, scripts, docs, aggregates) — 0 missing
