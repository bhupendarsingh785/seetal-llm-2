# SEETAL — TRAINED / RUNNING / PENDING (30 Dec 2026, 17:15 UTC = 22:45 IST)

## ✅ 1. TRAINED (ho chuka — file + number + evidence)
| # | Model | Params / size | Number | Jagah |
|---|---|---|---|---|
| 1 | **Text LLM mid** | 4.64M · 55.8 MB | 20,000 steps · val_ce 2.5345 · ppl 12.61 | `reports/kaggle-mid-model.pt` |
| 2 | **Text LLM big + SFT** | 13.75M · 165 MB | 20k steps · **val_ce 2.8662** · ppl 17.57 · SFT 1500 loss 0.0358 | Seetal-store release `big-model-20261230` (+ `reports/kaggle-big-model.pt`) |
| 3 | **VAANI (Kokoro fine-tune) v5** | 640 clips | stage1 10/10 · val_loss 0.598 · eval issue 1 | `reports/vaani-audit.json` |
| 4 | **VAANI v8 (naya account)** | 1,120 clips | **COMPLETE 30 Dec 17:07 UTC** — audit pending (naye account se) | Kaggle `shivanisharma097/seetal-vaani-train` |
| 5-12 | **Night checkpoints (8)** | 2.04M each | 6,000 steps · 46 rounds | `checkpoints/{behaviour,bhavna,varnmala,physics-math,sab,sab2,grown,model}.pt` |
| 13 | seetal_tts (smoke) | 273,681 params | sirf 3 steps = **adhoora** | `checkpoints/seetal_tts.pt` |

**Total trained = 11 (bina smoke) / 12 files.** Evidence: `reports/`, `checkpoints/`, Seetal-store.

## ⏳ 2. ABHI TRAIN HO RAHA (RUNNING)
| Kernel | Kya | Kab se | Status |
|---|---|---|---|
| `shivanisharma097/seetal-gpu-v2` | **text big + masked SFT** (#23, sft-masked.npz 1241 pairs) | 16:05 UTC (21:35 IST) | **RUNNING** |
| ~~seetal-vaani-train~~ | VAANI v8 | — | **COMPLETE 17:07 UTC** |

- Naya account `shivanisharma097` — quota 30h/week fresh
- Text kernel ka result aate hi: `reports/kaggle-mid-kaggle_report.json` + model

## ⛔ 3. PENDING (abhi train nahi hua) — 26 open tasks
**GPU wale (order me):**
1. **#17 Video model** — WeMM-Video-2B/4B 4-bit + LoRA (42 videos) — dataset `seetal-video-data` naye account par abhi nahi
2. **#15 seetal_tts asli training** — 273k → 2M+
3. **#5 Video generation** — Wan 2.2 TI2V-5B (T4 fp16)
4. **#25 TripoSR fine-tune** — ABO 500 pairs + LVIS 2,000 (abhi 15 pairs)
5. **#39 3D world model** (Mundus-style, 24GB GPU)
6. **#35 3DGS path** · **#36 4DGS** · **#38 textured mesh** · **#37 USD/glTF splat export** · **#40 OmniDiMM tokenizers**

**Data / CPU wale:**
7. **#16 Data 7.5M → 275M tokens** (Hindi corpora)
8. **#26/#41 ABO 500 pairs** — 15 ho gaye (442MB GLB + 5.9MB photos)
9. **#27 3DGS capture** (42 video → COLMAP → gsplat)

**Quality / system:**
10. **#18 KAMIYAN-LIST 23 open items** (T1-T9, A1-A7, V2-V3, D3-D4, W1-W3)
11. **#19 VFX eval (X2) + 2D bhav motion (X3)**
12. **#21 ALL TRAINED** — sab complete par
13. **#29-34 apni 6 kamiyan** (bhoolna, model chhota, apni awaaz, video/3D khaali, GPU nirbhar, sirf message par jaagna)
14. **#28 VAANI re-push** — ho gaya (naye account se COMPLETE)

## Rule
- **Trained** = file + number (val_ce/val_loss) + evidence
- **Running** = kernel RUNNING (log session end ke baad)
- **Pending** = koi checkpoint nahi ya sirf smoke
- `python3 scripts/trained_vs_pending.py` → "ALL TRAINED" tabhi jab sab complete
