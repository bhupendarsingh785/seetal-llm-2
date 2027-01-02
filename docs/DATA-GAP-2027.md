# Industry ka 3D / world-model data (2026) vs hamare paas — GAP

## Industry ne kya banaya (research 2 Jan 2027)
| Dataset | Scale | Kya |
|---|---|---|
| **OverMaps (OVR)** | 213K+ real scenes · 106M images · ~832 TB; 360Cam 2,712 scenes · 29 countries · 60 TB · 2,200 km | smartphone ARKit/ARCore · RGB, 4x4 poses, **3DGS**, COLMAP, depth, Qwen3-VL captions |
| **WorldRover-10M** | 10M sequences | Unreal Engine render · RGB + metric depth + camera trajectory + action signals + optical flow + 2D/3D tracks |
| **WildWorld** | 108M+ frames · 450+ actions | AAA game (Monster Hunter Wilds) · skeleton, world state, camera pose, depth |
| **SceneScribe-1M** | 1M videos | text + camera params + dense depth + 3D point tracks |
| **SpatialVID** | 21,000 h raw → 2.7M clips (7,089 h) | per-frame camera pose, depth, dynamic masks, motion instructions |
| **NVIDIA Lyra-SDG** | 59,031 images + 7,378 videos → 354,186 + 44,268 videos | 6 camera trajectories per sample, RGB + poses + depth (CC-BY-4.0) |
| **NVIDIA SDG-SynHuman** | 236,937 clips · 5,841 h | 4,050 digital humans, 8,184 animations, 198 indoor + 200 outdoor environments |
| **OmniWorld** (ICLR 2026) | multi-domain 4D | 4D world modeling: geometry + temporal dynamics |
| **Objaverse-XL** | 10.85M objects | 3D mesh (ODC-By) |
| **ABO** | 7,953 models · 147,702 listings | real product 3D (hamara source) |
| **MeshLex (HF)** | 158,588 GLB · 281.5 GB | ABO + ShapeNet + Objaverse + 3D-FRONT |
| **OmniObject3D** | 6,000 scans · 190 cat | mesh + point cloud + multi-view + video |

## Hamare paas kya hai (2 Jan 2027)
- **ABO: 259 image<->mesh pairs** (259 GLB + 246 images) — **ABO ke 7,953 ka 3.3%**
- Video: 1173 open-licence videos (Wikimedia), video-sft 5,250 pairs, video bundle v2 (5101 train / 567 eval)
- Text: 277,052 lines train-bundle; ALL-DATA-BUNDLE 68,366 rows
- Weather, movies, songs, trending videos, AI news, computer-use data (research se)

## GAP (sach)
| Cheez | Industry | Hamare paas | Gap |
|---|---|---|---|
| 3D mesh pairs | Objaverse-XL 10.85M / ABO 7,953 | **259** | **~30,000×** |
| Multi-view + camera pose | SpatialVID 2.7M clips / Lyra 354K | 0 | **0** |
| Depth + point track | SceneScribe 1M | 0 | 0 |
| 4D world model data | OmniWorld / WorldRover 10M | 0 | 0 |
| 3DGS scenes | OverMaps 213K | 0 | 0 |
| Human animation (digital humans) | NVIDIA SynHuman 236,937 clips | 0 | 0 |
| Action-conditioned world | WildWorld 108M frames | 0 | 0 |

## Kya karna hai (priority)
1. **ABO 7,953 tak** — S3 par sab available (CC BY 4.0) → 259 → 500 → 7,953 (disk/GitHub space chahiye)
2. **Objaverse** (HF `allenai/objaverse`) — shard 5,000 obj = 14.6 GB; ek shard se 5,000 pairs
3. **NVIDIA Lyra-SDG** (CC-BY-4.0, HF) — multi-view + poses + depth, 59K images → 354K videos
4. **SceneScribe-1M / SpatialVID** — camera pose + depth video (bad me)
5. **OverMaps / WorldRover / WildWorld** — bade (TB-scale), baad me
