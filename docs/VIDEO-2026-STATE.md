# Video system — duniya me 2026 tak kahan pahuncha (research)

## 1. 2026 ke open-weight audio-video models

| Model | Kiske | Params | Kya khaas | License |
|---|---|---|---|---|
| **LTX-2** | Lightricks | 14B video + 5B audio | dual-stream transformer, bidirectional audio-video cross-attention, modality-CFG, multilingual text encoder | open weights |
| **MOVA** | MOSS / OpenMOSS / SII | ~18B (A18B, 32B total) | single inference pass me video + synced audio, dual-tower + cross-attention, lip-sync SOTA | open |
| **NAVA** | Baidu | 6.3B | Align-then-Fuse MMDiT (Wan2.2 backbone), 720p 1-min, multi-timbre voice control (reference WAV), 25 audio latent tokens/sec | open |
| **Kandinsky 6.0 Video** | Kandinsky Lab | Pro 29B, Lite 3B | 5s, 44 kHz audio, lip-sync, T2AV + I2AV, super-resolution to 1920x1080 | MIT |
| **SANA-Video 2.5** | NVIDIA | 16.92B (14.32B video + 2.60B audio) | 1344x768 @ 24fps, 5–15s, 32 kHz stereo | Apache 2.0 |
| **Ovi 1.1** | — | 10B | 720p, Sync-C 7.48 | open |
| **Davinci** | — | 15B | 540p | open |
| **LTX 2.3 / 2.5** | — | 19B | 512p / Full-HD 2-stage | open |
| Closed | Sora 2, Veo 3, Kling, Seedance 2.0 | — | — | closed |

## 2. Architecture ka trend

- **Native audiovisual** — pehle video + audio alag (cascaded) banate the, ab ek hi model
  dono banata hai (dual-stream transformer, audio-video cross-attention, shared timestep).
- **Asymmetric dual tower** — video stream bada, audio stream chhota (LTX-2: 14B + 5B).
- **Align-then-Fuse** (NAVA) — pehle audio-video alignment space, phir text/speaker cross-attention.
- **Multi-timbre control** — reference WAV se per-speaker voice (NAVA `<S>...</S>` spans).
- **Modality-CFG** — audio-video alignment aur controllability ke liye.
- **RL post-training** + distillation (Kandinsky 6.0) — quality aur speed.

## 3. Benchmarks (kaise naapte hain)

- **Verse-Bench** — Sync-C / Sync-D (sync), IB, video quality, WER, PQ, FD.
- **AVGen-Bench** (Microsoft) — Vis, Aud (PQ), Text, Lip-sync, physics.
- **VABench** — speech quality, audio aesthetics, tv/ta/av alignment, lip-sync, desync, WER.
- Metrics: Sync-C (higher better) / Sync-D (lower), LSE-C / LSE-D (lip-sync), WER.

## 4. Hamare liye kya seekhna hai

- Chhota model (4.6M) me bhi **smooth motion + audio sync** ka principle wahi:
  position/velocity continuous, audio-video duration equal, bhav se motion.
- **Sync check**: audio duration == video duration; frame diff se frozen detect.
- **Lip-sync**: phoneme → viseme per frame.
- **Multi-timbre**: har character ki apni awaaz (VAANI: 48 voices).
- **Data**: TTS ke saath video data bhi (video + audio pairs).
- **Eval**: WER, Sync-C/D, lip-sync (LSE), frozen frame, duplicate shot.

## 5. Sources
- LTX-2 paper (arXiv 2601.03233)
- MOVA (github.com/OpenMOSS/MOVA)
- NAVA (huggingface.co/baidu/NAVA)
- Kandinsky 6.0 Video (arXiv 2610.05608)
- SANA-Video 2.5 (NVIDIA, model card)
- AVGen-Bench (github.com/microsoft/AVGen-Bench)
