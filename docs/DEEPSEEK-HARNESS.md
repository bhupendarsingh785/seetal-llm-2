# DeepSeek Harness (dsh) — research note (26 Dec 2026)

Source: user video (74.7s reel, iTN, 720x1280) + github.com/deepseek-ai/deepseek-harness
+ deepseek.com/harness + docs site.

## Video me kya kaha gaya (transcript se)
- "End of Claude Code, end of Codex" — DeepSeek Harness aaya hai.
- "2 din me 1 lakh stars — Kubernetes ko 10 saal lage" (claim — verified numbers niche).
- Sab kuch customisable: system prompts, reasoning, tool calls, results, subagent scheduling,
  context injections — poora visibility.
- Copilot/Claude Code me same model (Opus 4.8) hota hai, phir bhi Claude Code better —
  kyunki unki harness engineering better hai; par visibility/customisation nahi milti.
- DeepSeek Harness me local LLM plug kar sakte ho; "everything is a plugin".

## Verified (26 Dec 2026)
- Repo: deepseek-ai/deepseek-harness — MIT, TypeScript, **300,355 stars**, 37,871 forks.
  Created 13 Aug 2026. 250k stars 15 Oct 2026, 300k stars 25 Dec 2026.
  (Video ka "1 lakh in 2 days" claim verify nahi hua — repo 4.5 mahine purana hai.)
- Homepage: deepseek.com/harness · Docs: deepseek-harness.github.io/deepseek-harness
- Architecture: **everything-is-a-plugin**, Cordis framework par
  (paper: "A Programming Paradigm for Spatiotemporal Composability", arXiv:2608.25512).
- Run: `npx @deepseek-ai/dsh web` -> Web UI http://127.0.0.1:3080 (ya source se: pnpm install/build).
- Model-agnostic: DeepSeek API routes + pi-ai adapter (anthropic, openai, moonshotai, zai)
  + Custom Model API (OpenRouter, Ollama, vLLM, LiteLLM).
- Packages: llm, sandbox, mcp, subagent, team, workflow, browser-use, computer-use.
- Presets: Standard, Code, Minimal, Creator. Append-only session log + replay/fork,
  Git worktree review UI, desktop app (Electron), scheduled tasks, agent teams.
- **Developer preview** — breaking changes expected, not security-audited.

## Humare liye (SEETAL) kya seekhna hai
- "Harness" = model ke bahar ka system: prompts, tool loop, context, scheduling.
  Humara wahi kaam: model_gateway.py (provider-neutral, local-first, breaker),
  agent_runtime.py (DAG+checkpoint), knowledge.py (retrieval), smartness.py (calibration+planner).
- Naya jo seekhna hai: (1) plugin registry — har tool/skill ek plugin, (2) append-only
  session log + replay/fork, (3) subagent/team, (4) browser-use/computer-use.
- Yaad rakhna: harness ka model se rishta — dsh DeepSeek ke model ke liye bhi hai aur
  kisi bhi provider ke liye (Custom Model API).
