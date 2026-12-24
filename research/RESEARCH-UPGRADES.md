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

## Ablation ka natija (800 steps, same seed/data, 847k params)

| variant | val loss | Δ vs baseline |
|---|---|---|
| baseline | 4.2595 | — |
| qk_norm | 4.2839 | **+0.0244** (thoda kharab) |
| **wsd** | **4.0479** | **−0.2116** ✅ |
| ema | 4.2617 | +0.0022 (neutral) |
| **qk_norm+wsd** | **4.0232** | **−0.2363** ✅ |

**Faisla (naape ke hisaab se):**
- **WSD → default.** 800-step budget par bhi −0.21 val loss (ppl 70.8 → 57.3).
- **QK-Norm → off by default.** Paper (70M model, 9000 steps) me −0.63% tha;
  hamare 847k / 800-step par **+0.02** — ulta. Chhote budget par uska fayda
  nahi dikha. Option bana rehta hai (config flag), default nahi.
- **EMA → off.** Neutral (+0.0022) — 100-step tail averaging se fayda nahi.

**Sabak:** paper ka number apne scale par verify karna zaroori hai —
70M/9000-step ka recipe 847k/800-step par same nahi chalta.

---

## Sources

- IMU-1: Sample-Efficient Pre-training of Small Language Models — arXiv:2602.02522
- Anytime Pretraining (weight averaging) — arXiv:2602.03702
- WSD — Wen et al. 2024; IMU-1 §7.3

## Humare liye matlab

Ablation (800 steps, 847k params): **WSD −0.2116 val loss** → default.
QK-Norm +0.0244, EMA +0.0022 → off. Paper ka number apne scale par verify karo.
