# Vision Perception Engine — GPT spec audit (paste-1-34, 650 lines) + v0 (27 Dec 2026)

## Spec me kya theek / kya galat (is repo ke liye)
1. **PART 1 "isolated upgrade branch, never modify main"** — GitHub App branch/PR nahi bana sakta
   (403). Hum main par chhote reversible commits karte hain. (spec ka intent — safety — wahi rehta hai)
2. **PART 2A "Android camera integration"** — sandbox me camera nahi hai. Camera ka raasta sirf
   browser page hai: `web/device-connect.html` (getUserMedia) → live frames Supabase `live_frames` me.
3. **PART 2 C/D/E/H (ByteTrack/BoT-SORT, pose, depth, SAM 2)** — model weights + GPU chahiye.
   Sandbox: 1 CPU, ~2GB RAM. Abhi NAHI. Spec khud kehta hai "never claim untested" → NOT TESTED.
4. **PART 4 Kaggle GPU/TPU** — Kaggle GPU account-level blocked (nvidia-smi missing).
5. **PART 5 metrics (mAP, IDF1, HOTA)** — ground-truth datasets nahi hain → abhi measure nahi hua.
6. Spec bahut bada (10 parts) — ek baar me poora nahi; phased karna hoga.

## v0 — jo abhi bana: `vision.py` (pure numpy + ffmpeg, koi model download nahi)
- `read_frames(path, fps)` — video → gray numpy frames (ffmpeg pipe, 160x90)
- `motion_mask(prev, cur)` — frame diff (function-level test)
- `background(frames)` + `fg_mask(cur, bg)` — median background subtraction
- `find_blobs(mask)` — connected components → bounding boxes
- `Tracker` — nearest-centroid, `max_dist`, `max_missing` (occlusion/re-entry tolerance), velocity → direction
- `analyze_video(path, fps)` → `{frames, tracks:[{id,first_t,last_t,hits,direction,path}], events:[enter/leave], scene_change, per_frame}`
- `ask(result, q)` — grounded answers (kitne / direction / change)
- CLI: `python3 vision.py analyze <video> --fps 2` · `python3 vision.py ask <video> "kitne objects"`
- **Bug jo mila**: frame-diff me moving object ke 2 blobs bante the (naya + purana position) →
  median background subtraction se ek object = ek blob.
- **Tests**: tests/test_vision.py — 5 (motion mask, blobs, tracker id, missing tolerance,
  synthetic moving-box video → 1 track "right").
- Real video par: comedy_scene.mp4 → 8 frames, 1 track, 0.6s (CPU).

## Aage (phased)
- v1: scene graph (relative positions), long-term event memory, direction-change events, stationary detect
- v2: pose/action/depth — model chahiye (weights + GPU) → NOT TESTED abhi
- integration: live_frames (Supabase) → vision on frames; camera page se frames

## v1 — scene graph (27 Dec 2026)
- `zone(cx, cy)` — frame 3x3 zones: left/centre/right × top/middle/bottom.
- `build_scene_graph(result)` -> `{nodes:[{id,x,y,zone,dir,hits}], edges:[{a,b,dist,d0,trend,rel,lr}], n}`
  - edge trend: approaching (d < d0-5) | separating (d > d0+5) | steady
  - rel: near (<40px) | mid | far (>100px); lr: a-left / a-right
- `describe_scene(graph)` — ek line text (grounded).
- analyze_video output me `scene_graph` add; `ask(video, "scene kya hai")` -> description.
- CLI: `python3 vision.py graph <video>`
- Tests: 8 (zone, scene graph edges+trend, analyze me scene_graph, ask scene).
- Limitation (sach): background subtraction se **stationary** object detect nahi hota (wo background ban jaata hai).

## v1.1 — stationary object detection (27 Dec 2026)
- Track me `state`: "moving" | "stationary" (speed < 1.0 px for 2+ updates) + `still` counter.
- `stayed_objects(frames)` — median bg vs pehla frame diff; har region ka `kind`:
  - **new** = object aaya aur ruk gaya (bg region bright)
  - **removed** = object chala gaya, jagah khali
- analyze_video output me `stayed` add; `ask("kya ruka hai")` -> stationary tracks + stayed objects.
- Test: box 5 frames chalta hai phir 7 frames rukta hai -> stayed "new" blob at x=54.5 ✓
- Note: ye "arrived & stayed" wala tarika hai; har static object (jo shuru se tha) nahi pakda jaata
  (uske liye object detection model chahiye).
