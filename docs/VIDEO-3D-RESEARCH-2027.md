# VIDEO + 3D + AWAZ — RESEARCH (2 Jan 2027)

Sources: Blender Studio 4.5 LTS lighting-rendering theory; zachsimms.com Blender lighting/PBR; scenario-labs blender skills; Graspable blender lookdev; Gemini API TTS docs; Microsoft SSML + viseme docs; Sekin Indian voice settings.

## 1. Render engine
| | EEVEE | Cycles |
|---|---|---|
| tarika | real-time rasterizer (game engine jaisa) + optional screen-space ray tracing | path tracer (light bounces) |
| speed/frame | <1s – seconds | seconds – minutes |
| GI | light probes + screen trace | physically correct |
| shadow/reflection | good, screen-space limit | accurate |
| use | animation, preview | final stills, glass, bakes |

Rule: **EEVEE = iteration, Cycles = truth** (dono match karna chahiye).

## 2. Lighting (asli detail isse aati hai)
- **HDRI world** (Poly Haven / ambientCG, CC0) — World > Environment Texture; 1 step me realistic light. Strength = as shot; rotate Z.
- **Three-point:** Key ~45° side, 30–45° up (brightest, shadow direction) · Fill other side 25–50% of key · Rim behind, above.
- **Sun** angle 0.5° sharp / 2–5° soft. Light size = shadow softness.
- **Contact shadows** zaroori — koi object hawa me na lage (ground_z check).
- EEVEE: light probe sphere/plane/volume for indirect + reflections.

## 3. PBR material (5 maps)
- base color (sRGB) · metallic 0/1 (Non-Color) · roughness 0–1 (Non-Color) · normal · AO (Non-Color) · emission
- **Albedo non-metal 0.02–0.85 linear** — kabhi pure black/white nahi
- **Roughness me variation** realism zyada bechta hai, colour variation se
- Procedural texture (noise/Voronoi) infinite; bake karke image me daalo (glTF ke liye)
- Normal map OR displacement — dono nahi

## 4. AO / GI / Shadows
- AO skip karna = "pasted on floor" look (TexelAtlas look-dev playbook)
- Shadow maps per light, resolution + bias (acne vs peter-panning)
- Baked lightmaps (static) + 1 real-time light (moving) = common hybrid
- Reflection probes for shiny surfaces

## 5. Awaaz (TTS) — research
- **style/prosody control** — "high pitch, cheerful and excited inflection" jaisa style param; emotion badle to **script ko todna** (Gemini TTS docs)
- **SSML**: pauses (break), rate, pitch, emphasis
- **Viseme** (phoneme → muh ki shape) = lip-sync ke liye; Azure viseme events
- **Capability per voice family alag** — kai voice families SSML/rate/pitch support hi nahi karte (Chirp 3 HD)
- Compare: speaker identity · consonant clarity · vowel length · phrase endings · names/numbers
- Isliye: **line-level style + pauses + voice-per-character** + viseme se lip-sync

## 6. Fix plan (research se)
1. **Assets**: ABO/Objaverse GLB — bus, car, house, tree, person, building
2. **toonistaan spec → GitHub Actions → Blender** (EEVEE animation, Cycles truth frame)
3. **HDRI world + 3-point + sun** + contact shadow
4. **PBR maps** (base color, roughness, normal, AO) + bake
5. **AO + shadow + light probes**
6. **Kirdaar**: rigged mesh + walk cycle + chehra/emotion + viseme lip-sync
7. **Awaaz**: VAANI 30+ voices + bhav prosody + SSML pauses + LUFS -16
8. **Camera**: dolly/pan, DoF, 1920×1080, 24 fps
9. **QC gate**: frames dekho + audio check + insaan test → tab deliver

## 7. Test (har step, 2-3 baar)
- asset load + tri count
- 1 frame (EEVEE) → view_image → "building/bus/insaan lagta hai?"
- 10 frames motion; Cycles vs EEVEE match
- audio: duration, RMS, LUFS, silence, clip
- sync ±0.1s; full video fps/size/moov
