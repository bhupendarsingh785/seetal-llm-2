# Video AI — duniya kahan hai (Dec 2026) vs hamara system

## World level (2026 benchmarks)
- **Video-MME-v2**: best model Gemini-3-Pro **49.4** vs human expert **90.7** (gap ~41)
  — progressive 3-level: visual aggregation → temporal dynamics → multimodal reasoning [cite:fe6d26db]
- **VideoZeroBench**: best standard QA accuracy **24.8%** (Gemini-3.7-Flash); koi model **1.8%** se upar nahi
  jab answer + spatio-temporal localization dono chahiye [cite:d6fba609]
- **MMOU** (15,000 Q, 9,038 videos): best closed 64.2%, best open-source 46.8% [cite:75f105b2]
- **Video-MMMU**: 300 videos, 900 Q — LMMs aur human learners me bada gap [cite:8f1f71bc]
- **VideoZoomer** (7B): temporal zoom tool — agentic, +10.5 over base [cite:9ec60c22]
- **Kwai Keye-VL-2.0-30B-A3B**: MoE, 256K context, Video-MME-v2 42.4 (Gemini-3-Flash 52.4) [cite:b423fb18]
- **WeMM-Video**: 2B/4B/9B/35B-A3B omni-modal bilingual [cite:44c3cf99]

## Hamara video system (aaj)
| Cheez | Duniya | Hamare paas |
|---|---|---|
| Model | 7B-30B multimodal (MoE) | koi neural video model nahi |
| Frame sampling | temporal zoom, 256K context | 2 fps fixed (vision.py) |
| Tracking | neural + grounding | classical CV (blob + Tracker) |
| Scene cuts | — | `vision.continuity()` scene_cuts |
| Sync | AV sync benchmarks | `vision.av_sync()` |
| Data | 300-15,000 videos | 36 video (2,325 s), 674 audio |
| Eval | Video-MME-v2, VideoZeroBench | video_audit.py (frozen/motion) |

## Matlab
- Duniya video me bhi abhi 50% se neeche hai (human 90.7) — par hamare paas koi neural video model hi nahi
- Agla step: video encoder + temporal model, 36 video se training shuru; evals video-audit se
