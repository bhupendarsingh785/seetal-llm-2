# VAANI training — GPU raasta (27 Dec 2026 research)

## Asli zarurat (research)
Kokoro-82M fine-tune (StyleTTS2 recipe, Jeevav62/tts-finetune-recipes):
- Min **12 GB VRAM**, recommended 24 GB; 48 GB sirf GAN+SLM (WavLM) ke saath
- 16 GB par: `stage2.batch_size: 1`, `joint_epoch: 99` (GAN off — ~4 GB bachta hai), `max_len: 180`
- 8 GB card par bhi log fine-tune kar chuke (hidude562/kokoro-finetune: RTX 5060 8 GB,
  `--max-frames 160`, 4000 steps, 47 min)
- 1000 clips par: Stage 1 ~75 min + Stage 2 ~3 h (RTX 4090)
- Colab T4/L4 (15 GB) par log train kar chuke (issue #46: NaN check, no_grad se VRAM bachao)
- Kokoro original cost: ~$1000 / 1000 h A100 80 GB

**Matlab: 48 GB zaroori nahi — 16 GB (Colab free T4) kaafi hai agar GAN off + batch 1.**

## Routes (jahan se GPU milta hai)
| Route | GPU | Kya chahiye | Note |
|---|---|---|---|
| **Google Colab free** | T4 15 GB | Google account | **pehla raasta** — 16 GB config chalega |
| Colab Pro | L4/A100 | ₹ paise | 24 GB+ |
| **SageMaker Studio Lab** | T4 15 GB | account, card nahi | free 4h sessions |
| Lightning AI Studio | T4/L4 free credits | account | ~monthly free hours |
| Kaggle | T4x2 16 GB | account | **hamare account par blocked** (phone verify) |
| HF ZeroGPU | A100 slice | HF token + rights | token nahi hai |
| RunPod / Vast.ai | A40/4090 | $ (~$0.3–0.5/h) | paid backup |
| GitHub Actions | CPU only | — | sirf data/checks |

## Plan (jab GPU mile)
1. Data pehle (CPU par ho jayega): 8 bhav × 320 sentences × 4 teachers ≈ 10,240 clips
   (abhi 21 hain) — `scripts/vaani_teachers.py`
2. Colab: `Jeevav62/tts-finetune-recipes/kokoro-recipe` clone → config:
   `batch_size: 1`, `joint_epoch: 99`, `max_len: 180`, `g2p.language: hi`
3. Stage 1 → Stage 2 → voicepack → `KPipeline` se test
4. Test: WER (whisper small) + DNSMOS — vahi script jo abhi use hoti hai

## Rukawat
- Colab/SageMaker ke liye **user ka account login** chahiye (sandbox se nahi hota)
- Data abhi 21/10,240 clips — yeh CPU par ho sakta hai, GPU se pehle
