# Video training — setup (29 Dec 2026)

## Abhi kaun sa train ho raha hai
- **VAANI (audio) — RUNNING** (seetal-vaani-train, Kokoro fine-tune v6)
- **Text LLM — QUEUED** (seetal-gpu-v2, big 13.75M + SFT)
- **Video — abhi start nahi** (koi kernel nahi; yeh setup)

## Video training ke liye 3 cheez chahiye
1. **Videos Kaggle dataset me**: `seetal-video-data` (36 mp4, ~2,325 s) — abhi manifest me `/scratch/input` paths hain
2. **video-sft pairs**: `data/video-sft.jsonl` (180 pairs, vision.py se grounded) — bundle me hai
3. **Model**: WeMM-Video-2B/4B (Apache-2.0, Qwen3.5 backbone, Chinese-English) 4-bit + LoRA
   - 9B/35B T4 par nahi; 2B/4B ya Qwen2.5-VL-7B AWQ se haan
   - Hindi nahi — fine-tune se Hindi aayega

## Kernel skeleton: `kaggle/video-kernel/` (seetal-video-train)
- cell 1: GPU + internet check
- cell 2: dataset paths check
- cell 3: video-sft pairs count
- next: `pip install transformers accelerate bitsandbytes peft` → 4-bit load → LoRA

## Rule
- GPU slot: 2 sessions max (VAANI + text abhi) — video tab jab slot free ho
- license check: HunyuanVideo-1.5 se training nahi (license restrict)


## Update (30 Dec): data ab Seetal-storege- repo me hai
- github.com/bhupendarsingh785/Seetal-storege- : `videos/` (36), `audio/` (674), `meta/manifest.jsonl` — 710/710 hash verified
- Naam = `sha256_16` (manifest se) — 15MB batches me push (ek saath 360MB -> HTTP 502)
- Video kernel ab yahan se download kar sakta hai (public repo)
