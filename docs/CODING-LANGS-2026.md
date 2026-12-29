# Coding languages + AI model families 2026 (research, 29 Dec 2026)

## Nayi coding bhasha: Rattle (Anthropic, 17 Dec 2026)
- **Rust-like, dependently-typed** language; functions par `requires` / `ensures` **contracts** (AnTT proof assistant me likhe)
- Compiler proof obligations banata hai (MIR par), verified backend x86-64 Linux binary tak
- Goal: LLM ke likhe code ko **mathematically verify** karna; memory safety by default
- Apache 2.0 · research preview · security-audited nahi · x86-64 Linux only · frontend unverified
- **Kya seekhna**: contract likhna (requires/ensures), proof ka concept, verified build
- Hamare liye: yeh "verification" ka concept hamare `reward.py` (RLVR verifier) se milta hai —
  hamara verifier = answer check; Rattle = code proof. Dono ka idea ek: **claim prove karo**.

## AI model families (2026 timeline)
- **OpenAI**: GPT-5 (Aug 2025) → 5.1 → 5.2 → 5.4 (Mar 2026, 1M context) → 5.5 (Apr 2026) →
  5.6 Sol/Terra/Luna (Jul 2026) → GPT-6 Astra (Sep 2026) → 6.1 Sol (Sep 29) → 6.2 (Nov) → 6.3 Astra (Dec 11)
  — tiers: Astra (top), Sol (workhorse), Luna (cheap); ~1.05M context
- **Google Gemini**: 3.1 Pro (Feb 2026) → 3.5 Flash (May 2026) → 3.6 Flash / 3.5 Flash-Lite / Flash Cyber (Jul 21) →
  **Gemini 4 Argon** (GA Oct 13, 2026) — 1M context, text+image+audio+video+PDF
- **Anthropic Claude**: Fable 5.1, Opus 5.5, Sonnet 5.5, Haiku 5.5 — 1M context, text+image
- **Moonshot Kimi**: K2 → K2.5 (Jan 2026) → K2.6 (Apr) → K3 (Jul 16, 2.8T MoE, 104B active, 1M context) → K3.1 Pro (Oct 24)
- **DeepSeek**: V4 Pro/Flash preview (Apr 24, 2026; 1.6T/284B) → V4-Flash-0731 → V4-Pro-0813 → V4-Flash-Vision → V4.1-Flash (Sep) → V4.1-Flash-1017
- **Alibaba Qwen**: Qwen3.5-397B-A17B (Feb 2026, 262K context, text+image+video) → Qwen3.5-122B/35B/27B → Qwen3.6-Plus (Apr) → Qwen3.7-Max (May) → Qwen3.8-Max
- **Sarvam**: 2B (28L, hidden 2048) → 30B MoE (2.4B active, 65K) → 105B MoE (10.3B active, 128K, 12T tokens)

## 2026 me kya chahiye (hamare paas kya nahi)
| Cheez | 2026 me | Hamare paas | Gap |
|---|---|---|---|
| Context | 1M tokens | 256 | 4000x |
| Params | 30B-3T MoE | 13.75M | 2000x+ |
| Multimodal | text+image+video+audio | text only | poora |
| Tools/agent | MCP, computer use | **tool-use data ab** (`hindi-tool-use.jsonl` 8 tools) | training + computer use |
| Reasoning | RLVR/GRPO, thinking | SFT baaki | poora |
| Coding languages | Python/JS/TS/Rust/Go/C++/Rattle | Python/JS/HTML/SQL/bash/Java/C++ + Rust/Go/TS/MCP (ab) | Rattle (proofs) |
| Verification | contracts/proofs (Rattle) | reward.py (answer check) | code verifier |
| Data | 4T-12T tokens | 4.7M | 1000000x |
