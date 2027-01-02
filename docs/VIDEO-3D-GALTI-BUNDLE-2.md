# GALTIYON KA GEHRA BUNDLE — 2 (2 Jan 2027)

Bundle-1 (34 galtiyan) ke baad, aur gehrai se dekhne par ye bhi mili. Har row: galti | sabooot | asli wajah

## 1. AWAZ (TTS) ki galtiyan
| # | Galti | Saboot | Wajah |
|---|---|---|---|
| 1 | seetal_tts (273k) ko "voice system" bol diya | output 0.28-0.41 s/line | model chhota, data 640 rows, training adhoori |
| 2 | Kokoro use kiya par **voice mix nahi** (hf_alpha/hm_omega random) | 5 line me 2 hi voice | VAANI ke 30+ character voices (vaani-voices.json) ignore |
| 3 | **Bhav (emotion) zero** | koi prosody param nahi diya | bhav.py ka prosody()/expression() use nahi |
| 4 | **Rate/pitch nahi** — har line same speed | durs 2.55-3.70 flat | speed/pitch per character set nahi |
| 5 | **Pause/saans nahi** — line ke beech 0.55s flat silence | audio waveform | natural pause (comma/। par 0.2-0.4s, sentence par 0.6-0.9s) nahi |
| 6 | **Normalization** sirf peak (abs max) | clip ho sakta tha | LUFS/RMS target (‑16 LUFS) nahi |
| 7 | **Audio 24 kHz** par video 24 fps ke saath koi resample check nahi | — | audio pipeline me resample/bitrate test nahi |
| 8 | **Suno (listen) nahi kiya** — sirf duration dekha | deliver hua bina suni | koi audio QC (ASR WER / RMS / silence) nahi |
| 9 | **Hindi uchcharan** — "गाड़ियाँ", "कॉलोनी" jaisi dhwaniyan check nahi | — | shabdawali/uchcharan (seetal_tts/shabdawali.py, uchcharan.py) use nahi |
| 10 | **Ek hi awaaz** — kirdaar ke hisaab se voice change nahi | 5 line, 2 voice | character→voice map nahi banaya |

## 2. VIDEO (2D) ki galtiyan
| # | Galti | Saboot | Wajah |
|---|---|---|---|
| 11 | 2D me **shadow nahi** | frames | koi shadow layer nahi |
| 12 | **Depth/parallax nahi** — sab same plane | frames | layer speeds alag nahi |
| 13 | **Kirdaar ka walk cycle** sirf pair swing (sin) — haath nahi hilte, body bob nahi | code | animation rig nahi |
| 14 | **Chehra static** — aankh jhapakna, muskaan change nahi | frames | facial animation nahi |
| 15 | **Lip-sync nahi** — awaaz aur muh ka koi sambandh nahi | — | visemes (seetal_tts/visemes.py) use nahi |
| 16 | **Scene cut nahi** — ek hi scene 18s | — | shot list / cuts nahi |
| 17 | **Timing** — line khatam hone ke baad bhi scene wahi | — | line→scene timing map nahi (durs.json manually likhi!) |
| 18 | **durs.json haath se likha** (2.55,2.85,3.40,3.40,3.70) | script me | voice_gen me json.dump se pehle crash → manual |
| 19 | **Text/subtitle nahi** | — | caption track nahi |
| 20 | **Audio-video sync check nahi** | — | sync test nahi (drift) |
| 21 | **Video me koi bhav nahi** — udaas line par bhi wahi background | — | scene mood→palette map nahi |

## 3. 3D ki galtiyan (detail me)
| # | Galti | Saboot | Wajah |
|---|---|---|---|
| 22 | **Back-face culling nahi** — kuch faces ulta draw hote hain | code me abs(normal·light) | renderer me culling nahi |
| 23 | **Z-sorting (painter) sirf centroid se** — bade quad overlap par galat order | ground/road/building | proper z-buffer nahi |
| 24 | **Near-plane clamp se stretch** — ground/road khiche hue | frames | real clipping nahi |
| 25 | **Fog colour hardcoded** (190,210,235) | code | sky se match nahi |
| 26 | **Koi texture nahi** — flat fill | frames | image texture/UV nahi |
| 27 | **Koi shadow nahi** — building ki chhaya zameen par nahi | frames | shadow map nahi |
| 28 | **Koi ambient occlusion / GI nahi** | frames | — |
| 29 | **Koi reflection/specular nahi** — sab matte | frames | material model sirf diffuse |
| 30 | **Koi curve/mesh nahi** — sab box/triangle | code | geometry primitives box+quad |
| 31 | **Khidkiyan building ke bahar** (quad building face se aage-peeche) | frames | offset (z-fighting) |
| 32 | **Ped = 3 triangle** — koi patta/daali nahi | code | tree() me triangle |
| 33 | **Pahad = triangle** — barf ka triangle | code | — |
| 34 | **Insaan = 3 box** — koi chehra/haath/kapda/posture nahi | code person() | rig nahi |
| 35 | **Bus me 2 wheel box**, koi window frame, headlight, mirror nahi | code bus() | — |
| 36 | **Gaadi me sirf 2 box** | code car() | — |
| 37 | **Sadak par koi lane marking ka perspective check nahi** | frames | — |
| 38 | **Camera sirf dolly** — koi pan/tilt/roll, koi DoF nahi | code | — |
| 39 | **Koi motion blur nahi** | — | — |
| 40 | **Resolution 960×540** — HD nahi | — | — |
| 41 | **24 fps** par fast motion me stutter check nahi | — | — |
| 42 | **3D data (ABO 529, Objaverse, TripoSR) use nahi** | repo me data hai | asset pipeline nahi |
| 43 | **toonistaan spec nahi banaya** | — | — |
| 44 | **Blender/Actions render nahi** | — | "sandbox me nahi" bol kar chhoda |
| 45 | **Character consistency** (ek hi kirdaar har frame me wahi) — test nahi | — | — |
| 46 | **Physics** — bus/gaadi ka motion, wheel rotation, suspension nahi | — | physics engine use nahi |
| 47 | **Scale galat lag sakta hai** — building 7-16 m, insaan 1.8 m, bus 3.2 m — par camera/F se compare nahi kiya | code | scale test nahi |
| 48 | **Sky gradient har frame 75 rectangles** — slow | code | precompute nahi |

## 4. Process / tooling ki galtiyan
| # | Galti | Saboot | Wajah |
|---|---|---|---|
| 49 | **Har baar naya script** (make_video, render3d, voice_gen, frames_gen) | /scratch/work | ek pipeline nahi |
| 50 | **Ek hi repo me nahi rakha** (scripts /scratch/work me, repo me nahi) | render3d.py /scratch/work | commit nahi kiya |
| 51 | **Test nahi likhe** video ke liye (koi test file nahi) | tests/ me video test nahi | — |
| 52 | **Koi QC gate nahi** — deliver se pehle frames/audio check nahi (3 baar) | — | — |
| 53 | **Deliver ke baad hi pata chala** (user ne bataya) | user message | self-review nahi |
| 54 | **OOM 4 baar** (Kokoro+PIL ek process; 3 baar script crash) | logs | process split nahi kiya pehle |
| 55 | **Timeout 290s** me kaam nahi hua → background me daala | logs | perf plan nahi |
| 56 | **Samay ka hisaab nahi** — user ne poochha "kitna time" | — | estimate nahi diya |
| 57 | **"Ban gaya" bola** jab quality bar pass nahi hui | chat | honest-status rule |
| 58 | **User ne 3 baar bataya** tab samajh aaya | chat | pehli baar me poora padha nahi |
| 59 | **TOOLS.md / INVENTORY nahi dekha** pehle | — | Layer-0 rule skip |
| 60 | **Bhav/physics/checklist** — trained cheezein use nahi | — | checklist nahi |

## 5. Fix ka rasta (gehra, research-backed)
1. **Assets** — ABO/Objaverse GLB (bus, car, house, tree, person, building) → GLB loader → Blender
2. **toonistaan spec** (JSON) — scene, character, camera, timeline → GitHub Actions → Blender EEVEE/Cycles
3. **Material** — PBR texture + roughness/metalness + HDRI
4. **Lighting** — sun + HDRI, shadow, AO, DoF, motion blur
5. **Kirdaar** — rigged mesh, walk cycle IK, chehra/emotion, lip-sync (visemes)
6. **Awaaz** — VAANI 30+ voices + bhav prosody + pauses + LUFS normalize
7. **Camera** — dolly/pan/DoF; 1920×1080; 24 fps
8. **QC gate** — frames dekho, audio suno (RMS/ASR), sync check, insaan test — **pass hone par hi deliver**
9. **Test** — video tests/ me: asset load, 1-frame visual, motion, audio, sync, duration — 2-3 baar

## 6. Test plan (detail)
- V1 asset load: har GLB load + tri count
- V2 1 frame: building/bus/insaan pehchane jaate hain? (view_image)
- V3 10 frames: camera + kirdaar motion
- V4 audio: duration, RMS, LUFS, silence ratio, clip count
- V5 sync: audio duration vs video duration (±0.1s)
- V6 full: fps, size, moov, playable
- V7 insaan: "ye bus lagti hai?" — na → wapas
- V8 repeat 2-3 baar (flaky)
