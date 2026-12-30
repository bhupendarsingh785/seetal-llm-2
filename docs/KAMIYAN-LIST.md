# KAMIYAN LIST — Seetal system (29 Dec 2026, live)

| # | Kami | Status | Ilaaj |
|---|---|---|---|
| T1 | text model params 4.64M (chhota) | open | big 13.75M queue me; large 35M / xl 102M / xxl 285M tiers |
| T2 | context 128 tokens | open | big run block 256 |
| T3 | vocab 2000, fertility 3.68 tok/word | open | Sarvam-2B fertility 1.4-2.1 — naya tokenizer chahiye |
| T4 | val_ce 2.5345 / val_ppl 12.61 (high) | open | target val_ce <= 2.0, ppl <= 8 |
| T5 | generation bakwaas, sawal ka jawab nahi | open | SFT stage (401 pairs, 1500 steps) queue me |
| T6 | SFT probe 0/12 sahi | open | SFT ke baad dobara naapna |
| T7 | RLHF/DPO/GRPO nahi | open | preference data + RL stage baaki |
| T8 | multimodal nahi (text only) | open | vision.py/multimodal.py hai, training nahi |
| T9 | tools/function calling nahi sikha | open | agent.py hai, model ko sikhana baaki |
| T10 | eval harness nahi (perplexity ke alawa) | **fixed** | scripts/eval_model.py: val_ce + SFT accuracy (abhi val_ce 2.2959, sft 0.0) |
| A1 | seetal_tts params 273,681 (chhota) | open | target >= 2M |
| A2 | seetal_tts training sirf smoke (3 steps) | open | GPU 2-8k steps baaki |
| A3 | vocoder Griffin-Lim (neural nahi) | open | neural vocoder baaki |
| A4 | mel loss L1 only (GAN nahi) | open | adversarial loss baaki |
| A5 | data synthetic (640 teacher clips) | open | asli insan ki recording chahiye |
| A6 | WER/UTMOS eval nahi | open | vaani_eval.py hai, UTMOS/WER libs nahi |
| V1 | VAANI kernel RUNNING (complete nahi) | **fixed** | v5 COMPLETE: valid 640, stage1 val loss 0.598, eval FAILED even epochs (1 issue) |
| V2 | VAANI dataset 640 clips (target 1000+) | open | min-dur 1.5 -> 1,120 clips push me |
| D1 | bundle 156,343 lines (kam) | partial | **203,295 lines** (shabdawali 46,480 se); target 1M+ |
| D2 | shabdawali 1,035 shabd (kam) | **fixed** | 46,480 shabd (saare data se Devanagari shabd + g2p) |
| D3 | bhav/uchcharan files 10-30 entries | open | aur entries chahiye |
| S1 | system modules 17/17 import OK | ok | - |
| S2 | tests 319 passed | ok | - |
| S3 | ledger 84 rows 0 issues | ok | - |

## Naye mile (29 Dec, dobara check ke baad)

| # | Kami | Status | Ilaaj |
|---|---|---|---|
| F1 | data/train-bundle.txt stale (149,844 vs 156,343) | fixed | sync kiya |
| F2 | auto-dispatch loop (dono COMPLETE par phir dispatch) | fixed | bundle sha1 guard |
| F3 | heal sirf text kernel cover karta tha | fixed | dono kernels (max 2/din per kernel) |
| F4 | SFT file na mile to chup-chaap skip | fixed | hard fail (SystemExit) |
| F5 | NaN guard nahi tha training loop me | fixed | non-finite -> step skip; 10 lagataar -> ruk |
| F6 | text kernel purane mid config se queue me tha | fixed | fresh push big+SFT |
| F7 | VAANI ka log audit nahi tha | fixed | scripts/vaani_audit.py + workflow step |
| F8 | kaggle-status.json me vaani nahi tha | fixed | vaani bhi add |
| T11 | SFT pairs 401 (kam) | **fixed** | 1,241 pairs (shabdawali + bhav-vistar + sambandh + bolne-ke-tarike + awaz-realism + chalna) |
| T12 | tokenizer vocab 2000, fertility 3.39 (Sarvam 1.4-2.1) | partial | 4k -> 3.23, 8k -> 3.20 (1.5M char subset); poora corpus tokenizer baaki (10.7M chars par OOM) |
| T13 | koi benchmark score nahi | partial | eval_model.py (val_ce + sft accuracy); MMLU-type Hindi eval abhi baaki |
| V3 | VAANI = Kokoro (doosre ke weights) | open | seetal_tts apna model (A1-A4) |
| A7 | seetal_tts bhav conditioning untrained | open | GPU training ke baad |
| D4 | multicode/bahubhasha/chalna data chhota (78 lines) | open | aur entries |
| S4 | tests 323 passed | ok | - |

## Research ke baad naye gap (29 Dec, shaam 2)
| # | Kami | Status | Ilaaj |
|---|---|---|---|
| T14 | multicode data patla tha (92 lines, 14 bhasha) | **fixed** | 190 lines: har bhasha ka core (loop/function/class/error) + common bugs |
| T15 | Zig, Kotlin, Swift, Dart, Lua, Solidity — data nahi | **fixed** | data/hindi-bhasha-aur.txt (6 bhasha core) |
| T16 | frameworks (React, FastAPI, PyTorch, TensorFlow) — data nahi | **fixed** | data/hindi-frameworks.txt |
| T17 | Rattle ka poora syntax nahi (sirf 1 example) | **fixed** | data/hindi-rattle.txt (README se: contracts, unsafe verified, backend, bootstrap, limits) |
| T18 | tool-use data 8 entries (kam) | **fixed** | 52 tools (hindi-tool-use.jsonl) |
| T19 | model families data 27 lines (kam) | **fixed** | 60 lines: har family detail (tiers, MoE, MLA, YaRN, RLVR) |

## Video system (audit 29 Dec, paste-1-44)
| # | Kami | Status | Ilaaj |
|---|---|---|---|
| W1 | video model checkpoint nahi (koi neural video model trained nahi) | open | video training kabhi chali hi nahi |
| W2 | repo me MP4 nahi (manifest paths /scratch/input ke) | open | videos upload-only; manifest 36 video / 674 audio verified |
| W3 | vision.py classical CV hai (trained neural video understanding nahi) | open | neural video encoder chahiye |
| W4 | video capabilities (frame continuity, tracking, scene/character consistency, lip-sync, action recognition) | partial | scripts/video_audit.py: continuity + frozen + motion naap (2 real video test: 45 frames, motion 5.75; 8 frames, 21.06) |
| W5 | training-index: video 30 train / 6 val / 0 test (2,325 s) — audio 674 (6,127 s) | verified | — |

## CI majbut (29 Dec)
| # | Kami | Status | Ilaaj |
|---|---|---|---|
| C1 | tests data files gitignore me chhup jaati thi (video-models.json, video-sft, hindi-sft) | **fixed** | .gitignore me negation + `scripts/ci_preflight.py` (git ls-files check) |
| C2 | CI me Pillow nahi → test_image_stats ERROR | **fixed** | install pinned pillow + test skip if missing |
| C3 | dataset download step hatane se integration_check fail | **fixed** | optional download step wapas (continue-on-error) |
| C4 | CI me timeout/concurrency/cache nahi, deps floating | **fixed** | timeout-minutes 20, concurrency cancel, ubuntu-24.04, pip cache, pinned deps (torch 2.5.1+cpu, tokenizers 0.20.3, numpy 2.1.3, pillow 11.0.0) |

## 2D / VFX / sim (30 Dec)
| # | Kami | Status | Ilaaj |
|---|---|---|---|
| X1 | physics sim (cartoon-universe-studio physics2d.js) — collision/angular/wind nahi | open | add + tests |
| X2 | VFX (astra-vfx v2, 59 effects) ka quality eval nahi | open | vision.continuity + video_audit + physics_stats |
| X3 | 2D animation bhav-based motion (krodh/shok) partial | open | physics se speed/cadence |
| X4 | video generation model nahi (Wan 2.2 TI2V-5B plan) | open | docs/VIDEO-GEN-PLAN.md |

| T20 | big model post-SFT eval: val_ce 3.92 (mid 2.30 pre-SFT), sft_accuracy 0.10 (2/20) — SFT overfit, generalize nahi | open | SFT data mix/lr/epochs tune; eval same protocol |
