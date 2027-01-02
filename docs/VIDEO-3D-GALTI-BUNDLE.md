# VIDEO + AUDIO + 3D — GALTIYON KA POORA BUNDLE (2 Jan 2027)

Har galti, chhoti se badi, + root cause + fix + test. Ye hi sudhaar ka base hai.

## A. Video 1 — `demo-kahani.mp4` (reject)
| # | Galti | Root cause |
|---|---|---|
| A1 | Stick-figure: gol sir + patti body | PIL se 20-line drawing, koi asset nahi |
| A2 | Awaaz samajh me nahi, 0.3-0.4 s/line | seetal_tts base (273,681 params) use kiya, VAANI/Kokoro nahi |
| A3 | Video model se nahi banaya | SmolVLM2 video samajhta hai, banata nahi; video-gen (Wan 2.2) task #5 open |
| A4 | Deliver se pehle khud nahi dekha | koi QC gate nahi |
| A5 | mel transpose bug (griffin_lim) | (T,80) chahiye tha, (10,80) diya |
| A6 | ckpt config mismatch | large = dim192/layers4/heads6, default (64/2) liya |
| A7 | 3 baar OOM crash | Kokoro + PIL ek hi process me |
| A8 | audio 0-byte file | process timeout/OOM beech me |

## B. Video 2 — `kahani-subah.mp4` (2D, better, reject)
| # | Galti | Root cause |
|---|---|---|
| B1 | 3D characters use hi nahi kiye | toonistaan/Blender sandbox me nahi; Actions ka rasta chhoda |
| B2 | Awaaz me bhav/emotion nahi | bhav.py (prosody/expression) use nahi kiya |
| B3 | Flat 2D — realistic nahi | shading/texture/perspective nahi |
| B4 | Duniya adhoori — bus/gaadi/colony/building/nadi/pahad nahi | sirf ghar+ped+baccha |
| B5 | Ek hi kirdaar | multiple log/bheed nahi |
| B6 | Camera static | koi dolly/pan/parallax nahi |
| B7 | 1 line per 3.4s, saans/drama nahi | timing/pauses plain |

## C. Video 3 — `3d-colony.mp4` (3D box scene, reject)
| # | Galti | Root cause |
|---|---|---|
| C1 | **Building building nahi lagti** | har building = 1 box + chhote quad khidkiyan; koi mesh/texture/detail nahi |
| C2 | **Bus/gaadi bus-gaadi nahi lagti** | box() se bane; wheels 2 box; koi shape/curve nahi |
| C3 | **Insaan kathputli jaisa** | 3 box (pair, dhad, sir) — chehra, haath, kapde, posture nahi |
| C4 | **Zero texture / material** | flat colour; koi image texture, roughness, metalness nahi |
| C5 | **Lighting/shadow nahi** | sirf normal·light se brightness; shadow map/GI nahi |
| C6 | Ped = teen triangle | koi leaf/branch structure nahi |
| C7 | Zameen/sadak pehle gayab thi | near-plane clip (dz<=0.6) — clamp se theek (ek bug fix hua) |
| C8 | Pahad flat triangle | koi rock texture/detail nahi |
| C9 | **Trained 3D assets (ABO 529, Objaverse, TripoSR) use hi nahi kiye** | 3D data hamare paas tha |
| C10 | Blender/toonistaan use nahi kiya | "sandbox me Blender nahi" bol kar chhod diya — Actions par hota hai |
| C11 | Awaaz 3 line, bina bhav | Kokoro default voice, prosody nahi |
| C12 | Koi shadow/reflection/ambient occlusion nahi | renderer me feature hi nahi |

## D. Process ki galtiyan (sabse badi)
| # | Galti | Fix |
|---|---|---|
| D1 | **Deliver se pehle khud nahi dekha** (video 1,2,3) | QC gate: frames view_image + duration + audio check |
| D2 | "Ban gaya" bol diya jab quality kharab thi | honest-status: quality bar pass hone par hi deliver |
| D3 | **Tool chunne ki galti** — trained system chhod kar khud ka toy renderer likha | pehle TOOLS.md/INVENTORY dekho, phir chuno |
| D4 | Har baar naya script, purana asset use nahi | reuse: toonistaan spec, VAANI voices, 3D data |
| D5 | Bhav/emotion, physics, detail — "trained" hai par use nahi | checklist se har video me lagao |
| D6 | User ne 3 baar samjhaya tab jaake samjha | pehli baar me poora padho + check karo |

## E. Sudhaar — step by step (research-backed)
1. **3D asset-first** — bus/gaadi/ghar/ped/insaan ke asli GLB (ABO/Objaverse/TripoSR se) — box() band.
2. **Blender pipeline (toonistaan)** — spec JSON → GitHub Actions → Cycles/EEVEE render (texture, shadow, AO, GI).
3. **PBR material** — image texture + roughness/metalness + HDRI sky.
4. **Lighting** — sun + sky HDRI, shadow, ambient occlusion; camera DoF.
5. **Kirdaar** — rigged mesh + walk cycle (IK), chehra/emotion, kapde.
6. **Awaaz** — Kokoro/VAANI + bhav prosody (bhav.py: khushi/udaas/gussa), line-wise pause.
7. **Camera** — dolly + pan, depth of field; 24 fps.
8. **QC gate** — har deliver se pehle: frames dekho, audio sunno (duration/RMS), checklist.

## F. Test plan (multiple, repeated)
- T1 har asset load + poly count
- T2 render 1 frame → dekho (view_image) — building bus insaan pehchane jaate hain?
- T3 10 frames → motion check (camera + kirdaar)
- T4 audio: duration, RMS, silence, line sync
- T5 full video: duration, fps, size, moov atom
- T6 **insaan (reviewer) test** — "ye building/bus/insaan lagta hai?" — na ho to wapas
- T7 har test 2-3 baar (flaky pakdo)
