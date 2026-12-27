# Infinitary — "first mate + crewmates" desktop app (video note + research, 27 Dec 2026)

Video: "Claude Code and Antigravity make you productive; Infinitary makes you way more productive
— one leader agent runs all your other agents."

## Kya hai
- **Free, open-source desktop app** (macOS, Linux, Windows) — tumhara apna AI studio
- Ek **first mate** (leader agent) se baat karte ho (type ya bol kar) → wo kaam ko tasks me
  todta hai → har task ek **crewmate** (AI agent) ko deta hai
- Har crewmate apni **working copy** me kaam karta hai — tumhari files waisi hi rehti hain
- Result **cards** me aata hai: decision ka card ya result ka card
- **Tumhari hi subscriptions** par chalta hai: Claude (Claude Code), Codex (ChatGPT), Grok,
  Copilot, Kimi Code, OpenRouter, Amazon Bedrock, ya custom API

## Architecture (docs se)
- Loop: har message first mate ke paas jata hai → wo decide karta hai: **answer** (note card),
  **ask** (ek decision card), **steer** (running crewmate ko feedback), **spawn** (naya crewmate)
- First mate khud files edit nahi karta — jo bhi project ka file chahiye wo crewmate ko jata hai
- Antigravity (Google) sirf crewmates par chalta hai, first mate par nahi

## Video me dikha
- Cards **HTML** hote hain — diagram se samajh aata hai, lamba text padhna nahi padta
- Customizable; do laptop par bhi sub-agents chal sakte hain

## Hamare liye kaam ki baat
- Pattern: **leader agent + per-task worker + working copy + decision card** — yahi hamara
  12-agent council / orchestrator pattern hai
- Cards idea: jawab ko HTML/card me dena (hamare UI me bhi wahi)
