# SEETAL platform — blueprint phases C–G (26 Dec 2026)

Source: paste-1-31 blueprint (12 layers, phases A–H). Yahan phases C–G ka pehla
kaam hai — sab stdlib-first, tests ke saath.

## C — Model Gateway (`model_gateway.py`) — 8 tests
- Provider-neutral: `Provider.complete(prompt) -> {"text", "usage"}`.
- Adapters: `LocalProvider` (seetal_llm_v3 checkpoint), `OpenAICompatProvider`
  (OpenAI, Groq), `AnthropicProvider`, `GeminiProvider` — key env se
  (OPENAI_API_KEY, GROQ_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY).
- Local-first order: local -> openai -> groq -> anthropic -> gemini.
- `CircuitBreaker` (3 fail -> 60 s band, half-open try), retries, capability routing.
- CLI: `python3 model_gateway.py list | ask "..."`.

## D — Agent Runtime (`agent_runtime.py`) — 6 tests
- DAG plan: nodes {id, fn, deps, params}; Kahn topological order; cycle -> PlanError.
- State JSON checkpoint (`reports/runtime-state.json`), atomic save.
- Resume: jo node 'done' hai wo skip; failure -> 'failed' + error, dobara run par retry.
- CLI: `python3 agent_runtime.py demo | state`.

## E — Knowledge & Research (`knowledge.py`) — 5 tests
- Hybrid retrieval: BM25 (lexical) 0.7 + char-trigram Jaccard 0.3.
- Index JSON (`reports/knowledge-index.json`), docs/*.md se build.
- CLI: `python3 knowledge.py build | search "query"`.

## F — Multimodal (`multimodal.py`) — 2 tests
- `image_stats` (PIL), `video_probe` / `video_frames` (imageio_ffmpeg),
  `audio_to_text` (faster-whisper, numpy). Deps optional -> clear RuntimeError.

## G — Production hardening (`scripts/load_test.py`) — 1 test
- In-process backend par load test: concurrency, rps, p50/p95, error rate.
- Sample: 120 req, 6 concurrent -> 0 errors, ~2185 rps, p50 2.12 ms, p95 5.18 ms.

## Abhi baaki
- H — final acceptance (sab phases ka end-to-end).
- Real provider keys (gateway adapters live test), embeddings-based retrieval,
  ASR/vision model training, multi-node deployment.
