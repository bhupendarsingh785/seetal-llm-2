# ECC (Everything Claude Code) — research note (26 Dec 2026)

Source: user video (46.7s, Portuguese reel) + github.com/affaan-m/ECC (verified via GitHub API)
+ web sources. Catalog: docs/ECC-SKILLS.md (329 skills, frontmatter se).

## Video me kya kaha gaya
- Ek dev ne aisa project banaya ki Anthropic ke CEO tak hairan ho gaye; repo ke 250k+ stars.
- Naam: **ECC**. Andar: **64 agents, 261 skills, 84 commands/hooks** — Claude Code ke liye ready.
- Ek assistant ki jagah **poori dev team**: koi code likhta hai, koi test karta hai, koi review,
  koi repetitive kaam automate karta hai.
- Creator ne Anthropic hackathon jita (us project se).
- Log isi config ko sikhaane ke paise lete hain; usne sab free kar diya.
- Install: Claude Code me ek command.

## Verified (26 Dec 2026, GitHub API)
- Repo: **affaan-m/ECC** — MIT, **329,556 stars**, 48,026 forks, created 18 Jan 2026,
  homepage ecc.tools. Author: Affaan Mustafa (Anthropic hackathon jeeta, Sep 2025).
- Aaj ke counts: **329 skills, 72 agents, 99 commands** (video ke 64/261/84 purane hain —
  repo tezi se badhta hai).
- Structure: agents/ · skills/ (329 SKILL.md, ~86k lines) · commands/ · rules/ (145 files) ·
  hooks/ · scripts/ · docs/ (2239) · tests/ (719) · plugins/ · adapters: .cursor, .opencode,
  .codex, .kiro, .agents, pi/ etc (19 harnesses).
- Loop: **plan -> test -> implement -> review -> verify -> remember -> improve**.
- Skills format: SKILL.md — frontmatter (name, description, metadata.origin: ECC) + "When to Use",
  "Core Concepts", "How It Works" steps.
- Extra: hooks (tool events par), memory/instincts (session summary + continuous learning),
  AgentShield (security scanner: prompts, hooks, MCP config, permissions, secrets, agent files).
- Install: `npm install -g ecc-universal` (ya Claude Code plugin marketplace). Paid tier $19/mo
  (optional), OSS free.
- Harness-agnostic: Claude Code best; Codex, Cursor, OpenCode, Gemini, Zed, Copilot, Qwen, Kimi —
  capability-limited adapters.

## SEETAL ke liye seekh (kya copy karna hai)
1. **Skill = SKILL.md** (frontmatter name+description, "When to Use", steps) — humara plugin_registry
   me `kind="skill"` isi tarah rakh sakte hain.
2. **Loop enforce karna**: plan -> test -> implement -> review -> verify -> remember -> improve
   (humara smartness.py ka 9-step loop + agent_runtime DAG isi ka kaam hai).
3. **Hooks** — tool events par automation (humara plugin hooks: on/emit already hai).
4. **Continuous learning**: session se pattern nikaal ke naya skill banana (memory -> skill).
5. **AgentShield** jaisa security scan: prompts/hooks/config me injection risk check.
6. **Selective install**: minimal / core / full profiles (sab 329 skills load nahi karna).
