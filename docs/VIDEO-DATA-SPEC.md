# Video data — kya chahiye (research-based spec, 31 Dec 2026)

## Kaam kya hai
Video **samajhna** (caption + Q&A) — SmolVLM2-2.2B 4-bit + LoRA. Video *banana* nahi (wo #5 Wan 2.2 alag).

## Kitna
- **Target: 700–800 clips** (abhi 36) — alag-alag tarah ke
- Har clip: **3–30 s**, 2 fps sampling → max 8 frames
- Har clip se **8–10 Q&A pairs** → ~6,000 pairs

## Categories (counts — research + hamari zaroorat)
| Category | Count | Kyun |
|---|---|---|
| Insan behaviour (chalna, baithna, bolna, khana, hansna, dance) | 150 | kahani ke characters |
| Janwar/pakshi (kutta, billi, gaay, bhains, bakri, murgi, mor, kabootar, saap) | 120 | gaon ki duniya |
| Nature/weather (baarish, dhoop, nadi, pahad, ped, aandhi, barf) | 120 | scenes + physics |
| Gaon/kheti/kaam (hal, katai, paani bharo, lohar, mitti) | 100 | hamare story sets |
| Sheher/traffic (gaadi, bus, train, bheed, sadak) | 100 | contrast |
| Rasoi/khana (roti, chai, sabzi, aag) | 60 | daily scenes |
| Cheez + physics (pendulum, girta ball, paani dalna, dhuaan, aag) | 60 | physics sikhana |
| Sangeet/performance (dhol, bansuri, tabla, gaana, naach) | 40 | audio-video sync |
| Tyohar (diya, patang, mela) | 30 | Indian context |
| Khel (cricket, football, kushti) | 60 | action |

## Filters (faltu data na aaye)
- **Duration 3–30 s** (chhoti <2s bekar; lambi >30s cut)
- **Resolution ≥ 320p**, **file ≤ 20 MB**
- **Licence**: CC-BY / CC-BY-SA / CC0 / Public Domain (manifest me save)
- **Motion score** (frame diff) > threshold — static/photo-slide nahi
- **Screen recording / text-heavy / watermark** → reject
- **Audio-only, slideshow, animation-only** → reject
- Duplicate hash skip (`sha256_16`)

## Kaise (script)
`scripts/av_collect_commons.py --queries "<spec ke queries>" --max 800 --max-mb 20`
→ `data/open-raw/video-commons/` + `manifest.jsonl` (licence, sha, source)
→ phir `scripts/video_dataset.py` (vision.analyze_video se caption + Q&A)
→ `scripts/video_audit.py` (frozen/duplicate/continuity jaanch)
