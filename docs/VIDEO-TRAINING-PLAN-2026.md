# Video system — world-level plan (research, 29 Dec 2026)

## Duniya ka recipe (2026)
- **Architecture**: vision encoder (SigLIP/CLIP/DinoV2) + projector/resampler + small LLM [cite:76d5aa45]
- **2-stage training**: (1) feature alignment — encoder + LLM frozen, sirf connector train;
  (2) SFT — encoder frozen, LLM + resampler fine-tune [cite:76d5aa45]
- **Sampling**: fps sampling > uniform sampling (uniform se "video speed" badalta rehta hai) [cite:cb34f8bf]
  · 8–32 tokens/frame, 16 frames uniform bhi chalta hai [cite:5d751d13]
- **Data**: TinyLLaVA-Video = 397k pretrain + 491k finetune (LLaVA-Video-178K + Valley) [cite:f0bdfca7]
- **Text mix**: 10–14% text data zaroori (warna catastrophic forgetting) [cite:cb34f8bf]
- **Motion filter**: optical flow se motion score, static clips hatao [cite:5d751d13]
- **Long video**: 5-stage pipeline (NVILA), stage 5 = long-video extension [cite:f0a867b4]
- **Temporal grounding**: timestamps se query-moment pairs (745K InternVid) [cite:854d6a11]

## Hamara plan (chhota, Kaggle T4, apne data se)
### Step 1 — data (abhi)
- 36 video (2,325 s), 674 audio — manifest se
- `scripts/video_dataset.py` → vision.analyze_video se grounded caption + Q&A pairs
  (scene graph, tracks, direction, scene_change, continuity, av_sync)
- target: 36 video → ~300 pairs (har video se 8-10 sawal)

### Step 2 — encoder
- frozen vision encoder: SigLIP ya CLIP (ya CPU-friendly: DinoV2 small) — pehle chhota
- frames: 8-16 per clip, 2 fps (fps sampling)

### Step 3 — connector (Stage 1: feature alignment)
- projector: frame features → Seetal LLM embedding space
- encoder + LLM frozen, sirf projector train

### Step 4 — SFT (Stage 2)
- encoder frozen, LLM + projector fine-tune
- text mix 10-14% (Seetal ka text SFT data se)

### Step 5 — eval
- `scripts/video_audit.py` (frozen, motion, continuity) + scene-graph QA accuracy
- target: Video-MME-v2 style questions (hamare paas chhota set)

## Sach (abhi kya nahi hai)
- koi neural video encoder/model nahi
- video data 36 (duniya: 300–15,000 videos, 178k clips)
- GPU: Kaggle T4 (VAANI + text training already queued)
