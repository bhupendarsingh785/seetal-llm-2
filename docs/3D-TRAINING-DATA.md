# 3D studio training — CONCRETE plan (30 Dec 2026, research ke numbers ke saath)

## 0. Target model: TripoSR (MIT) — T4 par chalne wala
- **TripoSR**: ~420M params · `model.ckpt` 1.68 GB (fp32) · **~6 GB VRAM** (run.py default) · 512×512 in → mesh [cite:add6d323]
- speed: **<0.5 s** on A100; output `.obj` (vertex colour) → `--bake-texture` se xatlas UV + 2048² bake → `.glb` [cite:add6d323]
- license: MIT (code + weights) → commercial OK

## 1. Data — kya aur kitna
| Source | Kitna | Licence |
|---|---|---|
| **ABO** (photo ↔ mesh) | 7,953 GLB, 154 GB | CC BY 4.0 [cite:929fedac] |
| **Objaverse-LVIS** | 46K verified category | per-object [cite:929fedac] |
| **TRELLIS-500K** | **500K assets** (Objaverse-XL + ABO + 3D-FUTURE + HSSD + Toys4K, aesthetic filter) [cite:40f58e4e] | mixed |
| Objaverse 1.0 / XL | 800K / 10.2M | ODC-By [cite:d11053a4] |
| OmniObject3D / GSO | 6K / 1K real scans | CC BY 4.0 |

**Chhote step ke liye: ABO se 500 pairs + Objaverse-LVIS se 2,000** (500×4 view = 2,000 images)

## 2. TripoSR training config (paper se — copy karo)
- lr **4e-4**, AdamW, cosine, **warmup 2,000 steps**, batch **16/GPU**, weight_decay 0.05, clip_grad_norm 1.0 [cite:afbddfc2],[cite:4f4fb6cb]
- render **128×128 patches** (512 se random crop, foreground zyada), 128 samples/ray
- triplane **64×64×40**, NeRF MLP width 64 × 10 layers
- loss: λ_LPIPS **2.0**, λ_mask **0.05**
- fine-tune (Real3D recipe): lr **4e-5**, warmup 3,000, **40,000 iters**, equiv batch 80 [cite:8c6e916b]

## 3. 3DGS (capture) — gsplat (Apache-2.0)
- gsplat v1.6: **5.7 GB** at 30K iters (original 9.0 GB) · MCMC 1M Gaussians **1.98 GB**, 15m42s/scene [cite:0082a7db]
- 30K iters ≈ 30-40 min on RTX 4090; 7K ≈ 10 min (preview) [cite:8b682df3]
- input: COLMAP poses (ns-process-data) → gsplat train → PSNR/SSIM/LPIPS eval

## 4. Kaggle T4 (16 GB) plan — step by step
1. `pip install -U torch torchvision` + TripoSR repo (MIT)
2. ABO se 500 pair: `aws s3 cp --no-sign-request s3://amazon-berkeley-objects/3dmodels/original/...` [cite:929fedac]
3. blender/trimesh se 4 view render (512×512, gray bg) → (image, mesh) dataset
4. **LoRA/full fine-tune TripoSR: batch 4-8 (T4), grad_accum 2-4, lr 4e-5, 5k-10k steps** (paper 40k @8×48GB)
5. eval: Chamfer distance + PSNR/SSIM/LPIPS on 100 held-out
6. 3DGS: apne 42 video se 20-30 frame + COLMAP → gsplat MCMC cap 1M (2 GB) → T4 par ho jata hai
7. Bada TRELLIS.2 (24 GB) → L4/A100 ya GitHub Actions par

## 5. Eval (numbers, "lagta hai" nahi)
- Chamfer-L2 (mesh), F-score@0.05, PSNR/SSIM/LPIPS (render)
- baseline: TripoSR pretrained (official ckpt) — usse compare
- 3DGS: PSNR ≥ 28.95 (Mip-NeRF360 benchmark, gsplat) [cite:0082a7db]

## 6. Sach (kya nahi hai)
- hamare paas abhi 3D training data **0** (koi image↔mesh pair nahi)
- koi 3D model checkpoint nahi; TripoSR/SF3D install + 500 pair download = pehla kaam
- GPU: T4 16 GB → TripoSR fine-tune ho sakta hai (slow), TRELLIS.2 nahi
