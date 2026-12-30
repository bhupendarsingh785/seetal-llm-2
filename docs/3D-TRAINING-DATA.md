# 3D studio ki training — kya data chahiye, kahan se, kaise (30 Dec 2026)

## 1. Kya seekhana hai (4 model)
| Model | Input → output | Data chahiye |
|---|---|---|
| **Image → 3D mesh** | 1 photo → GLB mesh + PBR | (image, mesh) pairs |
| **3DGS capture** | multi-view photos → splat | multi-view images + camera poses |
| **Rig + animation** | character → bones + motion | rigged characters + mocap |
| **Physics** | sim parameters | physics engine sim data (Isaac/Newton) |

## 2. Datasets (research se) — licence + size
| Dataset | Size | Licence | Kya |
|---|---|---|---|
| **ABO** (Amazon Berkeley Objects) | 7,953 GLB + product photo, 154 GB | **CC BY 4.0** (commercial OK) | **photo ↔ mesh pair** — image→3D ke liye best [cite:929fedac] |
| **Objaverse 1.0** | 800K objects | ODC-By (per-object: CC-BY 4.0 721K, CC-BY-NC 25K, CC-BY-SA 16K, CC0 3.5K) [cite:d11053a4] | bada, par mixed quality — curated subset use karo [cite:929fedac] |
| **Objaverse-XL** | 10.2M objects, 1.37 GB index | ODC-By | pretraining scale [cite:9fa62697] |
| **Objaverse-LVIS** | 46K (verified category) | per-object | clean subset [cite:929fedac] |
| **OmniObject3D** | ~6,000 real scans (mesh, point cloud, turntable video) | CC BY 4.0 | real-scan quality [cite:929fedac] |
| **Google Scanned Objects (GSO)** | ~1,000 scans | CC BY 4.0 | realistic rendering [cite:d66307e8] |
| **ShapeNet** | 52K meshes | research only — commercial nahi [cite:d66307e8] | benchmark |
| **MeshLex-Data-Source** | 158,588 GLB, 281 GB (ABO 7,952 + ShapeNet 52,472 + Objaverse 45,975 + 3D-Front 52,189) | mixed | geometry-only, ready GLB [cite:7ed25f59] |

**Rule:** commercial-safe = ABO, OmniObject3D, GSO (+ Objaverse me CC-BY/CC0 objects). ShapeNet/3D-Front = research only.

## 3. Kaggle T4 (16 GB) par kya ho sakta
- TRELLIS.2 (4B, MIT) — 24 GB VRAM chahiye → **T4 par nahi** (Kaggle P100/L4 ya A100 chahiye)
- **Stable Fast 3D / TripoSR** — 6-8 GB, <1s draft → **T4 par chalega**
- 3DGS training (gsplat) — chhote scene par T4 par ho jata hai
- Plan: T4 par **draft model (TripoSR/SF3D) fine-tune**; bada TRELLIS.2 → GitHub Actions / A100

## 4. Hamara data (jo hai)
- 42 videos + 674 audio (Seetal-storege-) → frames + captions (`video-captions.jsonl`)
- `video-sft.jsonl` 210 pairs
- cartoon-universe-studio: 2D assets; toonistaan-studio: blender/make_hero.py

## 5. Steps (order)
1. **ABO se 500 image↔mesh pair** download (S3 unsigned: `aws s3 cp --no-sign-request s3://amazon-berkeley-objects/...`) [cite:929fedac]
2. Render 4 view + caption per mesh → (image, mesh, caption) dataset
3. TripoSR/SF3D fine-tune (T4, 6-8 GB) → eval: chamfer distance + render compare
4. 3DGS: apne video ke 20-30 frame + camera pose (COLMAP) → splat
5. Rig/motion: Mixamo + CMU MoCaps (free) → rig data
6. Physics: Isaac/Newton sim se synthetic data
