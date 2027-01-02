# AGLA KADAM — SEETAL (aakhri update: 29 Dec 2026, 14:37 UTC)

**Nayi session me sabse pehle: `python3 scripts/resume.py` chalao** (state + khule task + agla kadam). Phir yahi file padho. (Bhoolna nahi — yeh file hi yaad hai.)

<!-- STATE -->
## Abhi ka state (auto — `scripts/update_agla_kadam.py`, 2027-01-02 02:36 UTC)

- `seetal-gpu-v2` (text) → **COMPLETE**
- `seetal-vaani-train` (VAANI) → **COMPLETE**
- kaggle-status checked_at: 2027-01-02T02:36:42.732335Z
- CI → check `gh run list --workflow=ci.yml --limit 1`
<!-- /STATE -->
<!-- NUMBERS -->
## Numbers (auto)
- bundle: 277037 lines
- SFT: 1241 pairs · video-sft: 4489
- shabdawali: 46480
- tests: ? · ledger: 186 rows
<!-- /NUMBERS -->
## Task ledger: `docs/TASKS.json` — `python3 scripts/tasks.py list --open` / `add` / `done <id>`

## Trained vs Pending: `docs/TRAINED-VS-PENDING.md` · `python3 scripts/trained_vs_pending.py` (ALL TRAINED hone par batata hai)

## Agla kaam (order me)
1. **VAANI COMPLETE hote hi**: `reports/vaani-audit.json` padho; eval FAILED even-epochs issue dekho
2. **text big+SFT complete** → `python3 scripts/eval_model.py` (val_ce, SFT accuracy; abhi 2.2959 / 0.0)
3. **RLVR (GRPO)**: `scripts/grpo.py` BAN GAYA (group sampling + reward verifier + group advantage, CPU smoke chala). SFT ke baad isi se RLVR chalana
4. **Video training**: 36 videos → Kaggle dataset `seetal-video-data` upload → `kaggle/video-kernel` (WeMM-Video-2B/4B 4-bit + LoRA). Setup: `docs/VIDEO-TRAIN-SETUP.md`
5. **Data**: 7.5M → 275M tokens (Hindi wiki + corpora)
6. **Baaki open**: `docs/KAMIYAN-LIST.md` (seetal_tts 273k → 2M+, multimodal, bhav data)

## Swag ka rule: jawab se pehle poori screen padho
- user ne kya likha tha · maine kya jawab diya tha · kya pending hai
- bina dekhe mat likho — pehle padho, phir likho

## Bhool na jao (yaad rakhne wali baatein)
- List: `docs/KAMIYAN-LIST.md` (W1-W5 video, T1-T19, A1-A7, V1-V3, D1-D4, C1-C4, F1-F8)
- Plan: `docs/ASALI-TRAINING-PLAN.md`, `docs/VIDEO-TRAINING-PLAN-2026.md`, `docs/VIDEO-WORLD-2026.md`
- `docs/TRAINING-GAP.md` (token gap), `docs/TEST-NUMBERS.md`
- 20 open items (mostly GPU/data) · test_numbers 10/17 (7 FAIL = GPU-pending)
- Naya kaam se pehle: `git pull`, `python3 status.py`, `python3 scripts/evidence_ledger.py --verify`
- Har kaam ke baad: tests → ledger row → commit → push























