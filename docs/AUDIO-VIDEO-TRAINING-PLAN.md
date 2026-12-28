# Audio-Video system — training plan (27 Dec 2026)

Repo me kya hai: **voice (VAANI)** + **avatar page (lip-sync)** + **vision.py**.
Cartoon/3D video (toonistaan, cartoon-studio) alag repo me hai — plan usi ko jodta hai.

## A. Audio — VAANI (abhi RUNNING)
- Data: 1148 teacher clips (piper 320, tinyvoca 320, kokoro 320, crosscheck 188) → 208 merged clips (MERGE=6)
- Model: Kokoro-82M fine-tune (Colab notebook) / seetal-gpu-v2 kernel (20000 steps, mid) — **RUNNING**
- GPU: Kaggle 30h available
- Eval: WER (whisper small) ≤ 0.25 · DNSMOS ≥ 2.8 · bhav prosody (rate/pitch per bhav)
- Next data: 320 prakriti clips (bhaav) + 94 crosscheck sentences ka kokoro audio

## B. Lip-sync / viseme (avatar)
- Chahiye: har Devanagari akshar → viseme map + mouth shape table
- Data: `data/vaani-sentences.jsonl` (400) + `data/vaani-crosscheck-sentences.jsonl` (94) ka phoneme seq (misaki espeak `hi` se)
- Banane ka kaam: phoneme→viseme JSON (≈40 phonemes), avatar page me mouth shape keyframes
- Eval: viseme match on 20 sentences + boundary test

## C. Motion / animation (video system)
- Data bank: human motion stats (gait 1.37 m/s, stride 1.41 m, arm swing 32°/39°, blink 17/26/4.5 per min, gesture 2.1–10/min, sway 4 cm, speech 3–5 syll/s)
- Training: motion parameters ko bhav ke hisab se (krodh = tez gesture, shok = dheema)
- Eval: frame diff (frozen frame detect) · continuity (background same frame-to-frame) · camera angle change

## D. Video quality eval (training ka hissa)
- `quality.verify_video()` — har shot ka frame + pichhle se farak (3 frame kaafi nahi)
- Check: frozen shot, duplicate shot, audio-video duration sync (video dur vs audio dur)
- Benchmark: 10 video, har video ka report

## Order (jaldi)
1. VAANI (running) → result verify
2. Viseme JSON + avatar lip-sync (CPU, aaj ho sakta hai)
3. Motion/bhav table (data-collected → training)
4. Video eval harness (quality check)

## GPU budget (30h Kaggle)
- VAANI stage1+2: ~2–3 h × 3 run = ~9 h
- Eval (WER/DNSMOS): ~1 h
- Buffer: ~20 h
