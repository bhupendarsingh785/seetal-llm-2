# 2D animation + VFX + physics sim — kahan hai, kya upgrade karna hai (30 Dec 2026)

## Kahan hai (cartoon-universe-studio repo — 1.2 GB)
- **2D animation**: `plus/`, `plus2/`, `src/` (browser 2D studio, cartoon-universe-studio)
- **physics sim (JS, closed-form)**:
  - `plus/core/physics2d.js` (4.3 KB) — G=9.81, `ballistic(t,v0x,v0y)`, `dragMotion(t,v0,v1,k)` exact drag
  - `src/core/physics.js` (5.2 KB) — `stepInterval(stride,speed)`, `cadence()`, `speedFromAge()`
  - `data/physics.json` (1.1 KB)
  - `tests/unit/physics.test.js` — cadence 90-120, budha dheema, step 0.28 s min
- **VFX**: `tools-vfx/astra-vfx/` (50 files) — **ASTRA VFX v2**: 59 effects, 28 sound effects, CPU only,
  `shot.yaml` → `python -m vfx.render shot.yaml` → mp4; physics m/s (gravity, drag, bounce, sound sync)
  - `vfx/effects/{camera,comedy,elements,energy,matte_fx,physics_fx}.py`
  - `.github/workflows/vfx-test.yml` + `vfx-test`

## Upgrade plan
1. **physics sim**: physics2d.js closed-form hai (deterministic) — add: collision response, angular motion,
   wind, restitution; tests har formula ke liye (like physics.test.js)
2. **VFX**: 59 effects — add physics-based (aag/dhuaan flow, bijli, paani), aur
   **quality eval** — `vision.continuity` + `video_audit` (frozen/motion) + `physics_stats` (speed/accel/smooth)
3. **2D animation**: character motion bhav ke hisab se (krodh=tez, shok=dheema) — physics se speed/cadence
4. **Training**: physics formula data → bundle (already: `hindi-physics-math.txt` 38,971 lines + physics-upyog)
   + VFX output videos → `video-sft` pairs (vision.py se)

## Video generation feasibility (T4)
- **T4 = Turing → bf16 nahi** (fp16 only). Wan 2.2 TI2V-5B LoRA ~12GB — T4 ke liye hi recommended [cite:d2c2e0dd]
- LTX-2.5 (24GB) / HunyuanVideo 1.5 (24-32GB) T4 par nahi
- matlab: **haan, ho sakta hai — Wan 2.2 TI2V-5B fp16 + LoRA** (slow par chalega)


## VFX realism upgrade (30 Dec) — video se seekhe 12 badlaav
`tools-vfx/astra-vfx/vfx/effects/realism.py` me **9 naye effects** (total 68):
- procedural_noise (ret ke teele, fbm) · normal_map (height gradient se roshni) · roughness_map (specular noise)
- ambient_occlusion (neeche/kone chhaon) · soft_shadow (elliptical soft shadow) · hdri_sky (sunset gradient + sooraj)
- terrain_deform (line_dist se nishaan) · suspension_physics (damped sin bob) · volumetric_light (light shaft)

Test: `python tests/test_vfx.py` → **101/101 pass** (auto harness har effect: shape, finite, same-seed determinism, speed)
Bugs pakde gaye aur fix: line_dist tuple return, pos pixel coords (normalized nahi), suspension zero-shift (cos→sin, zeta 0.1)
