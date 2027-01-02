# Awareness (metacognition / self-model) — duniya bhar ki research (2 Jan 2027)

## Benchmarks (duniya bhar)
- **AwarenessBench** (ACL 2026) — 4 dimensions: metacognition, self-awareness, social, situational; 15 functions, 14,381 samples, 18 LMs. **Best model Gemini-2.5-Pro 66.1** · DeepSeek-R1 64.2 · GPT-5-Thinking 63.6 · median 57.9. **LMs metacognition + self-awareness me insan se peeche** (lowest human group 18.1% / 50.6% aage) — **social/situational me aage**.
- **MIRROR** (arXiv 2604.19809) — 8 experiments, 4 metacognitive levels, 16 models, 8 labs, ~250k instances, 5 measurement channels.
- **Monitoring Battery** (arXiv 2604.15702) — 524 items, 6 domains; metric **withdraw delta**; accuracy rank aur metacognitive sensitivity rank **ulti**.
- **Self-Awareness Index** (arXiv 2612.18003) — 18 frontier models, 5 behaviour categories (uncertainty, effort, authorship, sensitivity, preference).
- **Introspect-Bench** (arXiv 2603.20276) — introspection ko general knowledge se alag karta hai.
- **UA-Bench** (ACL 2026) — data uncertainty vs model uncertainty.
- **Do LLMs know what they are capable of** (ICLR 2026) — sab LLMs overconfident; newer/larger ka better discriminatory power nahi (Claude exception).
- **Mechanistic** (arXiv 2605.08942) — functional metacognition **linearly decodable** + steerable.

## Country / company ke hisaab se
**America**
- **Anthropic** — Emergent Introspective Awareness (2025): controlled internal state change → model kabhi pakadta hai, par **unreliable**; "reality check" (2026): bahut se tests input-signal se solve ho jaate hain
- **OpenAI** — "LLMs Must Be Taught to Know What They Don't Know" (2024) · Self-Awareness Index (2026, 18 models) · o-series reasoning me calibration
- **Google** — Gemini-2.5-Pro AwarenessBench #1 (66.1) · GWT markers evaluation (Preprints 2026)
- **Meta/others** — Self-modeling RL (EMNLP 2026)

**China**
- **DeepSeek** — DeepSeek-R1 AwarenessBench **64.2** (#2) · DeepSeek-V3.2-Exp meta-d′ experiments (Measuring the metacognition of AI)
- **Alibaba (Qwen)** — Qwen3-8B/235B-A22B in AwarenessBench · Qwen-UI / computer-use agents
- **Baidu/others** — world-model + GUI agents

**India**
- **Sarvam AI** — Indic models (Sarvam-2B/30B/105B) · Indic voice/agent systems
- **IIT/IISc** — VAANI, IndicVoices (speech data) — self-awareness research kam

**Global/others**
- **MIRROR, Monitoring Battery, AwarenessBench, Self-Awareness Index** — open benchmarks
- **Meta-d′ / SDT** (arXiv 2603.29693) — gold standard for metacognitive sensitivity

## Hamare paas kya hai (SSMA)
Self-model · observation (trace/span/event) · metacognition (ECE, withdraw delta) · 12-test eval ·
predictive self-model (Wilson LCB, Brier) · continual learning (bounded buffer, regression) ·
global workspace (capacity, refractory, diversity) · self-perception · self-understanding dataset + SFT

## Kya MISSING hai (duniya ke hisaab se)
| Cheez | Kaun karta hai | Hamare paas |
|---|---|---|
| **meta-d′ / SDT** (metacognitive sensitivity) | Measuring the metacognition of AI | nahi — sirf ECE |
| **Behaviour self-prediction** (effort, authorship, sensitivity) | Self-Awareness Index | sirf task success prediction |
| **Data vs model uncertainty** alag | UA-Bench | nahi |
| **Mechanistic probing** (internal states decodable) | arXiv 2605.08942 | nahi (chhota model ho sakta hai) |
| **AwarenessBench / MIRROR** jaise full benchmarks | 2026 | hamara 12-test chhota |
| **RL se self-modeling** | EMNLP 2026 | nahi (SFT only) |
| **Language/dimension**: Hindi awareness data | — | 0 |
