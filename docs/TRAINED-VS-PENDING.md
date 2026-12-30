# TRAINED vs PENDING — SEETAL models (30 Dec 2026, 03:13 UTC)

## ✅ TRAINED (jo ho chuka hai — alag)
| Model | File / jagah | Details |
|---|---|---|
| Text LLM (mid) | `reports/kaggle-mid-model.pt` (55.8 MB) | 4.64M params · 20,000 steps · val_ce 2.5345 · ppl 12.61 · 29 Dec 06:24 UTC |
| Text LLM (big + SFT) | v4 run complete (30 Dec 01:28 UTC) | 13.75M · block 256 · 20k steps · **val_ce 2.8662** · SFT 1500 steps loss 0.0358 — **model file lost** (157MB push fail + output overwrite); report: `reports/kaggle-big-report-fromlog.json` |
| VAANI (Kokoro fine-tune) | v5 COMPLETE (29 Dec 11:00) | valid 640 · stage1 val_loss 0.598 · eval failed even epochs (1 issue) — `reports/vaani-audit.json` |
| VAANI v7 | COMPLETE (30 Dec 01:29) | valid_entries 1 · stage1 1/10 epochs · val_loss 0.299 · 2 issues (adhoora) |
| Night checkpoints | `checkpoints/{behaviour,bhavna,varnmala,physics-math,sab,sab2,grown,model}.pt` | 2.04M each · 6,000 steps · 46 rounds |
| seetal_tts | `checkpoints/seetal_tts.pt` | 273,681 params — **sirf smoke (3 steps)** = adhoora |
| Video | — | **koi neural video model train nahi hua** |

## ⏳ PENDING (jo abhi train ho raha / baaki)
| Model | Status | Kaise |
|---|---|---|
| Text big + SFT (v5) | **RUNNING** | `seetal-gpu-v2` (re-run) |
| VAANI v8 | **RUNNING** | `seetal-vaani-train` (re-run) |
| Video model (WeMM-Video-2B/4B + LoRA) | **start nahi** | data: Seetal-storege- (36 video); `kaggle/video-kernel` |
| seetal_tts (asli training, 2M+ params) | pending | GPU |
| RLVR (GRPO) | code ready (`scripts/grpo.py`) | SFT ke baad |

## Rule
- **Trained** = ek file + number (val_ce/val_loss) + evidence hai
- **Pending** = koi checkpoint nahi ya sirf smoke
- Sab train ho jaane par: `python3 scripts/trained_vs_pending.py` → "ALL TRAINED" batata hai


## Eval harness (30 Dec, after fetch from Seetal-store)
- big model (post-SFT, step 1500): **val_ce 3.9216 · sft_accuracy 0.10 (2/20)**
- mid model (pre-SFT, step 20000): **val_ce 2.2959 · sft_accuracy 0.00**
- Note: big ckpt is post-SFT (metrics overwritten at SFT step 1500: val_ce 0.0358 = SFT loss), mid is pre-SFT → direct compare nahi
- Weakness: SFT loss 0.0358 (overfit) par sft_accuracy sirf 0.10 → SFT generalize nahi kar raha
