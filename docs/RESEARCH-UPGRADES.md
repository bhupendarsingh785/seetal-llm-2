# Research se upgrades (24 Dec 2026)

Arjun: *"aaghe deep learning deep research deep analys deep think test karke
har tarike se check karo or upgrade karna chahiye"*

## Deep research — 2026 ke small-LM recipes

**IMU-1: Sample-Efficient Pre-training of Small Language Models**
(arXiv:2602.02522) — ablations (70M model, 9000 steps):

| intervention | train loss Δ |
|---|---|
| **QK-Norm** | **−0.020 (−0.63%)** ← sabse bada |
| Normalized Value Residual | −0.013 (−0.38%) |
| LayerNorm Scaling | −0.012 (−0.36%) |
| Per-Head Gating | −0.002 |
| sab mila kar | −0.053 (−1.64%) |

- **QK-Norm**: Q aur K ko per-head RMS-normalize karo →
  attention logits bounded, softmax saturate nahi hota,
  activation **kurtosis** girta hai (heavy tails = instability).
- **WSD** (Warmup-Stable-Decay): 20% decay cosine ke **barabar** aata hai
  (3.125 vs 3.125); stable checkpoint aage continue karne ke kaam aata hai.
- **Weight averaging** (Anytime Pretraining, arXiv:2602.03702):
  tail averaging + simple schedule cosine ke barabar, horizon-free.

## Kya implement kiya

| upgrade | kahan | default |
|---|---|---|
| **QK-Norm** | `ModelConfig.qk_norm` → `Attention.q_norm/k_norm` (RMSNorm per head) | off |
| **WSD schedule** | `train.lr_at(..., schedule="wsd")` — warmup → 0.55× stable → 20% decay | cosine |
| **EMA / weight averaging** | `train(..., ema_last=N)` + `ema_state()` | off |

**Tests**: `tests/test_upgrades.py` — 7 tests (QK-Norm cache/causal/params,
WSD shape, cosine end, EMA average). Sab pass.

## Ablation (chala rahe hain)

`scripts/ablate.py --steps 800` — same seed/data/steps, ek-ek cheez badal:

baseline · qk_norm · wsd · ema · qk_norm+wsd

Report: `reports/ablation.json`. **Jo naapa jaye wahi upgrade — jo fayda na
de use default me nahi lagayenge.**
