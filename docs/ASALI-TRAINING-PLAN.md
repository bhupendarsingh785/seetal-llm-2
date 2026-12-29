# Asali training plan — 2026 ke hisaab se (29 Dec 2026)

## Research (2026)
- **SFT-then-RL** standard hai: SFT → RLVR (GRPO). SFT unique examples 1 epoch < half data 2 epochs [cite:8d718110]
- **Scale sabse bada lever**: model scale ~50pp >> paradigm ~10pp >> online/offline ~9pp >> loss fn ~1pp [cite:48dc7d32]
- ≤1.5B: **SFT sabse strong offline**; preference methods (DPO) se behtar; online RL = token-level SGRPO [cite:48dc7d32]
- SFT > GRPO alone for tool-call accuracy (82.8% vs 69.1%); hybrid best [cite:1b57da3a]
- 4-stage distillation: teacher RL → forward-KL warmup → on-policy distillation → student RL [cite:215aac92]
- Synthetic data: report generator, filter, teacher, verifier [cite:0262b5c9]

## Hamara rasta (chhote model ke liye, Kaggle T4)
### Stage 0 — data (abhi)
- bundle 157,584 lines (~4.7M tokens) · SFT 1,241 pairs
- target: 50M-300M tokens (Chinchilla big 13.75M = 275M)

### Stage 1 — pretrain (chal raha)
- big 13.75M, block 256, 20,000 steps, val_ce target ≤2.0

### Stage 2 — SFT (script me laga hai)
- 1,241 pairs, 1,500 steps, lr 1e-4
- 2 epochs (research: half data 2 epochs > unique 1 epoch)
- naap: SFT probe accuracy (abhi 0/12)

### Stage 3 — RLVR (GRPO) — naya, banega
- reward = verifier (`scripts/reward.py`): exact match / contains / numeric match
- GRPO: 8 samples per prompt, reward ke against, group-normalized advantage
- SGRPO (token-level) format-sensitive tasks par [cite:48dc7d32]
- data: SFT prompts + verifiable answers (shabdawali phonemes, swar, matra, numbers)

### Stage 4 — distillation (jab bada teacher ho)
- teacher (Sarvam-2B ya apna large) → forward-KL warmup → on-policy distillation → student RL
- hamara: teacher ke bina bhi chalta hai, par quality kam

### Stage 5 — eval (har stage ke baad)
- perplexity (val_ce), SFT accuracy, GRPO pass@k, WER/UTMOS (audio)
- `scripts/test_numbers.py` + `reports/eval-golden.json`

## Rule
- Har stage ke baad: naap (number), fail to nahi hua, checkpoint save, ledger row
- Data har stage ka report: generator, filter, teacher, verifier
