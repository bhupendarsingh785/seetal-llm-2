# Video/Audio galtiyan — jo user ke test me pakdi gayin (2 Jan 2027)

Har galti yahan note hoti hai taaki dobara na ho. Format: kya galti thi | kyun hui | fix

## Demo 1 — `demo-kahani.mp4` (reject)
| # | Galti | Wajah | Fix |
|---|---|---|---|
| 1 | **Stick-figure video** — sirf gol sir + patti body | PIL se 20 line ka drawing | layered 2D cartoon ya 3D scene |
| 2 | **Awaaz samajh me nahi** (0.3-0.4 s/line) | seetal_tts base (273k params) use kiya | **Kokoro/VAANI** voices |
| 3 | **Video model se nahi banaya** | SmolVLM2 video *samajhta* hai, banata nahi; video-gen (Wan 2.2) = task #5 open | video-gen ya 3D scene |
| 4 | **Deliver se pehle khud nahi dekha** | koi QC gate nahi | deliver se pehle frames + audio check |
| 5 | Mel transpose bug | griffin_lim(mel) ne (T,80) chahiye tha, (10,80) diya | `.T` |
| 6 | Checkpoint config mismatch | large ckpt dim=192/layers=4/heads=6, default liya | SIZES se config |
| 7 | 3 baar OOM se crash | Kokoro + PIL ek hi process me | voice aur frames alag process |

## Demo 2 — `kahani-subah.mp4` (2D, better but rejected)
| # | Galti | Wajah |
|---|---|---|
| 8 | **3D characters use hi nahi kiye** | toonistaan/Blender sandbox me nahi — Actions par hota hai; maine rasta chhoda |
| 9 | **Awaaz me bhav/emotion nahi** | bhav.py (prosody/expression) use nahi kiya |
| 10 | Simple 2D look — realistic nahi | flat shapes, shading/texture/perspective nahi |
| 11 | Duniya adhoori | bus, gaadi, colony, buildings, nadi, pahad — kuch nahi |
| 12 | Ek hi kirdaar | multiple log / bheed nahi |
| 13 | Camera static | koi camera move / parallax nahi |

## Rules (ab se)
1. Deliver se pehle **frames khud dekho** (view_image) + audio duration check
2. **3D scene** ke liye toonistaan spec -> GitHub Actions (Blender)
3. Voice = VAANI (Kokoro) + **bhav prosody**
4. Ek scene me: zameen, aasman, building, ped, gaadi, log, pahad/nadi — sab
5. Realistic look: perspective, shading, shadow, depth
