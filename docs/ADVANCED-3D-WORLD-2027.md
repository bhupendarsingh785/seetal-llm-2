# Advanced 3D / world-model frontier (2 Jan 2027) — kya bade models kar rahe hain, hum kya alag karein

## Frontier (research se)
| Model | Kya |
|---|---|
| **HY-World 2.0** (Tencent) | text/single-image/multi-view/video → 3DGS world; 4 stage: HY-Pano 2.0 → World-Nav → WorldStereo 2.0 → WorldMirror 2.0; **weights + code open**; Marble-level |
| **Martel** (Atlas) | single image → explicit persistent 3D world, 80 m blocks, 3DGS/PBR mesh, layout tiling = infinite; **3D assets + RGB-D captures ek volumetric representation me** (data scarcity ka ilaaj) |
| **MoWorld-1.5** | reconstruction-native world model: MoPano-360 → MoLM → MoNav → MoSpace (3DGS), cross-view consistency |
| **One2Scene** (ICLR 2026) | panorama anchor views → feed-forward GS scaffold → NVS generator; bade camera motion par stable |
| **WonderZoom** (CVPR 2026) | **multi-scale** 3D world (landscape → microscopic), scale-adaptive Gaussian surfels + progressive detail synthesizer |
| **ArgsWorld** | autoregressive diffusion transformer → **explicit 3DGS scene**; reconstruction + generation + extrapolation ek model me; 3D Self-Forcing distillation |
| **LYRA** (NVIDIA, ICLR 2026) | video diffusion ka implicit 3D gyan **3DGS decoder me self-distill**; multi-view data ki zaroorat nahi; text/image → 3DGS; dynamic bhi |
| **Wayfarer** | training-free 3DGS expansion; VLM agent consistency check; image gen + 3D world reference |
| **Pano2World** | single indoor panorama → persistent explorable 3DGS |
| **FlexWorld** | single image → flexible-view (360° + zoom) 3D scenes |

## Common thread (kya sab kar rahe hain)
1. **3DGS** (Gaussian Splatting) hi output representation ban gaya — mesh nahi
2. **Panorama first** → trajectory → expansion → reconstruction (4-stage)
3. **Self-distillation** (video diffusion ka 3D gyan → explicit 3D) — multi-view data ki kami ka hal
4. **Consistency** = sabse bada problem (VLM agent se check, memory mechanism, cross-view)
5. **Data scarcity** → synthetic + RGB-D + video ka reuse
6. **Multi-scale + infinite expansion** (layout tiling, outpainting)

## Hum kya ALAG / advanced kar sakte hain (Seetal ka angle)
1. **Chhote data se** — LYRA jaisa self-distillation: hamare 1,173 open-licence videos + 529 ABO pairs se 3DGS decoder train (multi-view data nahi chahiye)
2. **Video → 3DGS** (hamare paas video data zyada hai, 3D mesh kam) — video diffusion ka 3D gyan nikalna
3. **Consistency checker apna** — VLM agent ki jagah hamara `verify_feedback` + `cheat_guard` + `block_diffusion` (sasta, offline)
4. **3D world + physics** — hamara physics module (distance, disha, gravity) 3DGS world me inject — bade models me ye nahi hai
5. **Multi-scale**: WonderZoom ka idea hamare 2D/3D studio me — camera zoom par detail synthesize
6. **Self-model + world model ka jod** — "main is world me kahan hoon" (SSMA + world state)
7. **CPU-first**: hamara sab kuch T4/CPU par chalta hai; bade models 24–80 GB GPU maangte hain

## Agla kadam (practical, hamare resources me)
- [ ] video → frames → COLMAP poses → 3DGS (gsplat) — **task #27/#35** (abhi 0)
- [ ] LYRA-style self-distill: video diffusion (chhota) → 3DGS decoder (T4 par)
- [ ] `verify_feedback` ko 3D consistency check me lagao (novel view vs 3DGS render)
- [ ] WonderZoom-style scale-adaptive surfels (2D studio me pehle)
- [ ] physics injection: 3DGS world me gravity/collision (physics2d module se)
