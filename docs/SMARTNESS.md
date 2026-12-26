# SEETAL SMARTNESS INTELLIGENCE CORE (SSIC) — 26 Dec 2026

Source: user ke do documents — "SMARTNESS INTELLIGENCE — MASTER SYSTEM DIRECTIVE"
(English) aur Hindi explanation (9 capabilities, modules, metrics, 3 levels).
Code: `smartness.py` · Log: `reports/smartness-log.jsonl` · Tests: `tests/test_smartness.py`

## 9 capabilities (S M A R T N E S S)
| | Naam | Kaam |
|---|---|---|
| S | Situational Understanding | uddeshya + paristhiti samajhna — bina samjhe kaam shuru nahi |
| M | Multi-Dimensional Analysis | technical, logical, math, resource, security, performance, cost, risk — sab drishtikon se |
| A | Adaptive Intelligence | paristhiti badle to rasta badalna — rukna nahi |
| R | Reasoning & Decision Making | tathya vs anumaan alag; vikalp tulna; kaaran + confidence likhna |
| T | Task Optimization | duplicate hatana, maujood code reuse, kam resource |
| N | New Knowledge Acquisition | docs, papers, naye algorithm — source ke saath; gyaan != model training |
| E | Error Detection & Elimination | root cause -> fix -> regression test -> evidence |
| S | Self-Improvement | baseline se tulna; sudhaar test se verify |
| S | Strategic Self-Management | kaun sa kaam chalu / bacha, kiska agent, kahan rukna hai |

## Loop
UNDERSTAND -> ANALYZE -> REASON -> PLAN -> OPTIMIZE -> EXECUTE -> VERIFY -> LEARN -> IMPROVE

## Rules (safety / change control)
- verified functionality ko bina zaroorat todna nahi
- important data backup ke bina overwrite nahi
- bina verification "complete" nahi bolna
- failure ya adhura kaam chhupana nahi
- protected config bina ijazat nahi badalna
- untrusted info ko verified gyaan nahi maanna
- har bada badlav reversible, auditable, verifiable

## Metrics (reports/smartness-log.jsonl se)
total, success_rate, avg_confidence, failures, error_recurrence.
Har decision record: when, task, decision, evidence, confidence, result.

## CLI
    python3 smartness.py check
    python3 smartness.py record --task "..." --decision "..." --evidence "..." --confidence 0.9 --result ok
    python3 smartness.py metrics

## Deep research (26 Dec 2026) — isi tarah ke loop ka evidence
- Reflexion (NeurIPS 2023): verbal reflection + episodic memory se agle try me sudhaar.
- ReVeal (ICLR 2026): self-verification + tool-based evaluation — 20+ turns tak code sudharta hai.
- Critique (Aarhus, 2025): iterative self-improvement me ~70% errors verification stage se aate hain;
  verification accuracy sabse zyada matter karti hai.
- "Verify by Doing" (2026): actor + evaluator saath evolve karein.
- DeepVerifier (2026): rubric-based verification se 8-11% accuracy gain.
- TIDE (EMNLP 2026): test-time improvement — looping aur memory burden ko maapo.
- Takeaway: sabse bada lever = **verification** (E) + evidence. Isliye SSIC me
  har decision ke saath evidence + confidence likhna zaroori hai.

## Intelligence Core v2 (26 Dec 2026) — deep research se
Research (calibration): confidence calibration ke 2 standard metric —
**Brier score** = mean((confidence − outcome)²), proper scoring rule (chhota = behtar);
**ECE** = Σ_bins (n_b/N)·|avg_conf_b − avg_acc_b| (reliability diagram).
ECE binning par depend karta hai; Brier proper hai — dono rakho.

Kya add hua (`smartness.py`):
1. **Corrupt-line counting** — `load(return_errors=True)` ab kharab JSONL lines chup-chaap
   chhodta nahi, ginta hai; `metrics()` me `corrupt_lines`.
2. **`calibration()`** — Brier + ECE + reliability buckets (10 bins); CLI: `python3 smartness.py calibration`.
3. **Task planner** — `plan(goal, steps)` -> task id; `set_step(id, idx, status)`
   (pending/in_progress/done/failed); `reports/tasks.json`; CLI: `plan`, `tasks`, `step`.
4. `kaggle/agent.py` status: **active kernel** (seetal-gpu-v2) hi maayne rakhta hai —
   purana deprecated kernel ERROR ho to poora system fail nahi dikhta.

Tests: smartness 5 -> 9; total 130 OK.

## prompts/ se juda (27 Dec 2026)
- `planner_prompt(goal, last_step, state)` → prompts/planner.md render
- `review_prompt(change, evidence)` → prompts/review.md render
- `plan()` task me `prompt: {name: planner, version: v}` record
- CLI: `python3 smartness.py prompt planner --goal "..." --last-step "..." --state "..."`
  · `python3 smartness.py prompt review --change "..." --evidence "..."`
- tests: tests/test_prompts.py me 2 aur (suite 197)
