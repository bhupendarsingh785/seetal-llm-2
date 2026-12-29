# AGLA KADAM — SEETAL (aakhri update: 29 Dec 2026, 14:37 UTC)

**Nayi session me sabse pehle yahi padho.** (Bhoolna nahi — yeh file hi yaad hai.)

## Abhi ka state (29 Dec 14:37 UTC)
- `seetal-vaani-train` (VAANI audio, Kokoro v6) → **RUNNING**
- `seetal-gpu-v2` (text big 13.75M + block 256 + SFT 1,241 pairs) → **QUEUED**
- `seetal-gpu-probe` → COMPLETE
- CI → **success** (368 tests, ledger 110+ rows 0 issues)
- kaggle-check workflow har 30 min: status, output copy, heal (max 2/din), vaani audit, auto-dispatch (bundle sha1 guard)
- Status file: `reports/kaggle-status.json` · kernels: `seetal-gpu-v2`, `seetal-vaani-train` (bhupendra785)

## Numbers (29 Dec 14:37)
- bundle: 207,933 lines · ~7.5M tokens · 0 dups
- shabdawali: 46,480 · SFT: 1,241 pairs · video-sft: 180 pairs (36 video)
- trained text model: `reports/kaggle-mid-model.pt` (mid 4.64M, val_ce 2.5345) → LocalProvider default
- val_ce target ≤2.0 · Chinchilla big = 275M tokens (abhi ~39x kam)
- tests: 368 · ledger: 110 rows · `python3 status.py` → MODELS section

## Agla kaam (order me)
1. **VAANI COMPLETE hote hi**: `reports/vaani-audit.json` padho; eval FAILED even-epochs issue dekho
2. **text big+SFT complete** → `python3 scripts/eval_model.py` (val_ce, SFT accuracy; abhi 2.2959 / 0.0)
3. **RLVR (GRPO)**: `scripts/grpo.py` BAN GAYA (group sampling + reward verifier + group advantage, CPU smoke chala). SFT ke baad isi se RLVR chalana
4. **Video training**: 36 videos → Kaggle dataset `seetal-video-data` upload → `kaggle/video-kernel` (WeMM-Video-2B/4B 4-bit + LoRA). Setup: `docs/VIDEO-TRAIN-SETUP.md`
5. **Data**: 7.5M → 275M tokens (Hindi wiki + corpora)
6. **Baaki open**: `docs/KAMIYAN-LIST.md` (seetal_tts 273k → 2M+, multimodal, bhav data)

## Bhool na jao (yaad rakhne wali baatein)
- List: `docs/KAMIYAN-LIST.md` (W1-W5 video, T1-T19, A1-A7, V1-V3, D1-D4, C1-C4, F1-F8)
- Plan: `docs/ASALI-TRAINING-PLAN.md`, `docs/VIDEO-TRAINING-PLAN-2026.md`, `docs/VIDEO-WORLD-2026.md`
- `docs/TRAINING-GAP.md` (token gap), `docs/TEST-NUMBERS.md`
- 20 open items (mostly GPU/data) · test_numbers 10/17 (7 FAIL = GPU-pending)
- Naya kaam se pehle: `git pull`, `python3 status.py`, `python3 scripts/evidence_ledger.py --verify`
- Har kaam ke baad: tests → ledger row → commit → push
