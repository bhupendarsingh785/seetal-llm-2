# 3D duniya ka latest — Dec 2026 (deep research, har chhota-bada)

## 1. Gaussian Splatting (3DGS) ab poora industry standard
- **4DGS (animated splats)**: LichtFeld Studio 0.5.5 (23 Dec) — multi-camera capture se ek animated splat; formats `.asog` (Animated SOG), Open4DGS TRiGS `.trigsbin`; playback, editing [cite:17b109ba]
- **Native GPU SLAM** (COLMAP ke bina) — LichtFeld 0.5.5: video/360/LiDAR track, loop closure, BA; 1.5 km loop: 0.45 m error (0.14 m RTK ke saath) [cite:17b109ba]
- **LiDAR training profile** — flat splats, depth+normal supervise in metres [cite:17b109ba]
- **AWS Splat Toolbox v1.1.0** (MIT-0, 18 Dec): textured mesh extraction (TSDF + xatlas UV + bake → `.mesh.glb`), FLUX.2 klein 4B se novel-view repaint, SAM 2.1 person masks, sky masking, GPS priors; PyTorch 2.14.1, CUDA 13.2, COLMAP 4.2.1, SPZ 3.0.0 [cite:05e4de2e]
- **Sony XYN Lab apps** (28 Dec): browser me splat editing (level, delete, scale, fill holes; .ply/.splat/.ksplat/.sog/.spz) + splat se video + USD camera export [cite:f79db9c2]
- **Pixar RenderMan 28** — USD se native Gaussian splat render [cite:a6bf867f]
- **Spirula Studio** (free, open source trainer) + SLAM pass for 360 [cite:20a18f7d]
- **TypeGPU Kit 0.2.0** — WebGPU splats with multi-LOD [cite:04de2b85]

## 2. 3D world models (naya wave)
- **Mundus (SperidLabs, 29 Dec)**: open-source 3D large world model — text / 1-4 photos / panorama → explorable scene, **single 24 GB consumer GPU** (RTX 4090). fast ~1 min, dev 11-15 min. `.sog`/`.ply` → Unity/Unreal/Blender. Licence: custom (commercial < $5M revenue, no API hosting, no military/surveillance) [cite:f94ce00d]
- **Tencent Hy World 3** — editable 3DGS worlds from text/images [cite:a6bf867f]
- **SceneRoll** — unbounded 3DGS scenes stable as they grow [cite:04de2b85]
- **OmniDiMM (EPFL, NeurIPS 2026)** — any-to-any model: 20 modalities (text, RGB, depth, normals, masks, meshes, splats, NeRF, voxels, SDF); 7 naye 3D tokenizers (VQ-VAE on dense grids); 1B checkpoints + tokenizers open; dexterous grasping 83.3% vs 54.8% [cite:c8d7de98]

## 3. Engines / pipelines
- **Unreal Engine 5.9** (Dec) [cite:add7bbc4]
- **Unsplat** — Blender me splat ko object-by-object rebuild + USD export for NVIDIA Isaac Sim; **blender-anything** (Claude Code plugin) — camera pose + real-world scale estimate [cite:add7bbc4]
- **H3 Image-to-Splat v2** — full-sphere 3DGS in ComfyUI [cite:04de2b85]
- **Awesome Gaussian Skills** — 1,292 catalog [cite:04de2b85]

## 4. Hamare liye kya karna hai
1. `toonistaan-studio` me 3DGS/4DGS path add (apne 42 video → splat; LichtFeld/gsplat)
2. USD + glTF (KHR_gaussian_splatting) export — already `tools/3d_export.py` (glTF 2.0 GLB)
3. Mundus-style world model — 24 GB GPU (Kaggle T4 16 GB par nahi; paid A100/L4)
4. OmniDiMM tokenizers — 3D format ko token me badalne ka raasta
5. Data: ABO 15 pairs ho gaye (task #26), 500 target
