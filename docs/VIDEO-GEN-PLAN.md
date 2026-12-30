# Video generation — best training plan (research 30 Dec 2026)

## Model choice (Kaggle T4 16GB ke hisaab se)
| Model | Params | LoRA VRAM | License | T4? |
|---|---|---|---|---|
| **Wan 2.2 TI2V-5B** | 5B | ~12 GB | Apache 2.0 | **haan — T4 ke liye recommended** [cite:d2c2e0dd] |
| Wan 2.1 T2V-1.3B | 1.3B | ~12 GB (rank-16, batch 4) | Apache 2.0 | haan [cite:4c01754e] |
| LTX-2.5 | 22B DiT | 24 GB min | LTX-2.x Community | **nahi — T4 par train nahi hota** [cite:d2c2e0dd] |
| HunyuanVideo 1.5 | 8.3B | 24-32 GB (LoRA rank-16, 480p) | Tencent (EU/UK/KR bahar) | nahi [cite:6469374c] |

**Pick: Wan 2.2 TI2V-5B** (Apache 2.0, T4-friendly) — LoRA rank 32, 500 steps, lr 1e-4, 512 res [cite:d2c2e0dd]

## Data (hamare paas)
- `data/video-captions.jsonl` — **42 captions** (vision.py se grounded: scene graph, tracks, direction)
- `data/audio-video/prompts-t2v.jsonl` — **50 prompts** (nature/city/people/...)
- videos: `Seetal-storege-` repo (36 + 6 commons = 42)
- **zaroorat**: 10-50 images/clips ek style/subject ke (LoRA ke liye kaafi) [cite:d2c2e0dd]

## Steps
1. captions check (42) → 10-50 best chuno (ek style: jaise "Seetal cartoon style")
2. Kaggle kernel: `pip install unsloth`, Wan 2.2 TI2V-5B load (bf16), LoRA train (500 steps, rank 32, lr 1e-4)
3. eval har output par: `scripts/video_audit.py` (frozen/motion) + `vision.continuity` (scene cuts) + `vision.physics_stats` (speed/accel/smooth)
4. quality bar: frozen_ratio < 0.3 · motion > 1.0 · smooth True

## Physics
- video me physics: gravity 9.8 m/s2, projectile R = v^2 sin(2θ)/g, camera lens 1/f, light inverse-square
- `vision.physics_stats()` — speed px/s, accel px/s², smooth — generated video ka physics check

## Sach
- abhi koi video generation model nahi hai (sirf understanding tools)
- T4 par Wan 2.2 TI2V-5B LoRA hi realistic rasta hai
