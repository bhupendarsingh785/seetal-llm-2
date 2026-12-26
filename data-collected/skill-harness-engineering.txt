# Harness Engineering — research note (27 Dec 2026)

Source: user video (59.5s) + walkinglabs/learn-harness-engineering + LangChain blog + arXiv.

## Video me kya kaha (transcript se)
- "AI me abhi sabse bada skill hai **Harness Engineering** — aur koi iske baare me baat nahi kar raha."
- Tum already harness use karte ho: Claude Code = harness, Codex = harness.
- "AI model sirf ek **dimaag** hai — soch sakta hai, par kuch nahi kar sakta.
  **Harness use body deta hai**: tools, memory, rules & checks."
- Claude Code ka harness coding ke liye bani body hai — par tum kisi bhi kaam ki body bana sakte ho:
  video editing, research, dukaan chalana. **Same model, new harness = new body.**
- Body bahut matter karti hai: LangChain ne model wahi rakha, sirf harness badla —
  unka coding agent Terminal-Bench me **top 30 ke bahar se top 5** me pahunch gaya.
- Seekhne ke 3 steps: (1) ek chhota sa agent khud banao (2) GitHub pe free course
  "learn harness engineering" — 8 projects (3) apna ek boring weekly kaam chuno aur uske liye harness banao.

## Verified
- **Course:** github.com/walkinglabs/learn-harness-engineering — **14 lectures + 8 projects**.
  Harness ke **5 subsystems**: Instructions (AGENTS.md/CLAUDE.md) · State (progress.md, feature_list,
  git log, session handoff) · Verification (tests, lint, type-check, smoke) · Scope (ek feature ek baar,
  definition of done) · Session lifecycle (init.sh start, clean state end).
  "Model decides WHAT code to write; harness governs WHEN, WHERE, HOW — harness model ko smart nahi banata,
  output reliable banata hai."
- **LangChain:** deepagents-cli, wahi model gpt-5.2-codex — Terminal Bench 2.0 me **52.8% -> 66.5%**
  (+13.7 points), Top 30 -> Top 5. Sirf 3 knobs: system prompt, tools, middleware/hooks.
  - Self-verify loop (plan -> build -> verify -> fix), PreCompletionChecklistMiddleware
  - LocalContextMiddleware (cwd/tools inject), time-budget warnings
  - LoopDetectionMiddleware (same file pe N edits -> "reconsider")
  - reasoning budget: xhigh-high-xhigh "reasoning sandwich" (sirf xhigh = 53.9% timeouts)
  - Trace analyzer skill se errors analyse -> targeted harness changes
- Aur courses: AbhishekAshtekarDev/harness-engineering (11 projects, Python), AdilShamim8/Harness-Engineering,
  RichmondAlake/agent_harness_course, sanjaynandanj/harness-engineering-from-scratch.
- Papers: arXiv 2612.00693 (harness advantage model-specific?) · 2610.04433 "What Does a Harness Buy? Tokens, Mostly"
  · 2611.33757 TransHarness (harness evolution, weights badle bina).

## SEETAL ke liye
Humara harness pehle se adha bana hai: model_gateway.py (tools/providers), agent_runtime.py (state+checkpoint),
smartness.py (loop + calibration), plugin_registry.py (tools/skills), night rotation (verification: tests).
Baaki: 5-subsystem checklist ke hisaab se gaps bharo — scope (ek feature ek baar), session handoff note,
observability (trace), loop detection, reasoning budget.
