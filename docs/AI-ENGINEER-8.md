# AI Engineer ke 8 area — 160 concepts (26 Dec 2026)

Source: video "AI engineer banna hai? Then master these 8 things" (@backendlore).
Sahi order: 1 Backend -> 2 LLM -> 3 RAG -> 4 AI Agents -> 5 Evals -> 6 AI System Design
-> 7 AI Security -> 8 Deployment. 20 concepts per area = 160.

## 01 Backend (20/160) — build: URL shortener + rate limiter + job queue
HTTP & REST · API design · Auth: JWT, OAuth · Postgres · Indexes · Transactions ·
Redis caching · Rate limiting · Message queues · Background jobs · Webhooks ·
Idempotency · Retries & backoff · Timeouts · WebSockets, SSE · Docker · CI/CD ·
Logging · Metrics · Load balancing

## 02 LLM (40/160) — build: streaming CLI chatbot + token counter
Tokenization · Transformers · Self-attention · Context window · KV cache ·
Temperature, top-p · System prompts · Few-shot · Structured outputs · Function calling ·
Reasoning models · Prompt caching · Token pricing · Hallucinations · Multimodal input ·
Streaming · Fine-tune vs prompt · LoRA · Quantization · Distillation

## 03 RAG (60/160) — build: "Chat with your PDFs" with citations
Embeddings · Cosine similarity · Chunking · Vector databases · pgvector ·
HNSW index · Metadata filters · BM25 · Hybrid search · Reranking · Query rewriting ·
HyDE · Contextual retrieval · Parent-child chunks · Document parsing · Citations ·
GraphRAG · Agentic RAG · Recall@k · MRR & nDCG

## 04 AI Agents (80/160) — build: agent jo calendar tool se meeting book kare
Tool calling · Agent loop · ReAct · Planning · Reflection · Short-term memory ·
Long-term memory · MCP servers · MCP clients · Context engineering ·
Context compaction · Agent handoffs · Orchestrator-worker · State, checkpoints ·
Human in the loop · Stop conditions · Error recovery · Agent frameworks ·
A2A protocol · Computer use

## 05 Evals (100/160) — build: RAG app ke liye 50 sawaal ka eval set
Golden datasets · Error analysis · LLM as a judge · Pairwise compare · Rubric scoring ·
Faithfulness · Answer relevance · Context precision · Context recall ·
Tool-call accuracy · Trajectory evals · Regression suites · Evals in CI · Online evals ·
A/B tests · User feedback · Tracing · Prompt versioning · Cost & latency evals ·
Red-team evals

## 06 AI System Design (120/160) — build: mini LLM gateway (router + cache + fallback)
Model routing · Fallbacks · Semantic caching · Prefix caching · Token budgets ·
Streaming replies · Time to first token · Throughput, latency · LLM gateway ·
Provider rate limits · Batch inference · Async pipelines · Multi-tenant design ·
RAG vs fine-tuning · Context management · Queue-based agents · Idempotent tools ·
Observability · Cost per request · Cost optimization

## 07 AI Security (140/160) — build: apna agent todo, phir usko guard karo
Prompt injection · Indirect injection · Jailbreaks · OWASP LLM Top 10 ·
Input guardrails · Output validation · PII redaction · Data leakage ·
Least-privilege tools · Tool sandboxing · Secrets management · Agent authorization ·
Human approval · RAG access control · MCP server trust · Data poisoning ·
Content moderation · Audit logs · Rate-limit abuse · Red teaming

## 08 Deployment (160/160) — build: open model serve karo, cost/1K requests naapo
API vs self-hosting · vLLM · Continuous batching · PagedAttention · INT8 / 4-bit ·
GGUF, local models · GPU types, memory · GPU vs API cost · Autoscaling · Cold starts ·
Serverless inference · Speculative decoding · Model versioning · Canary releases ·
Shadow traffic · Drift monitoring · Latency SLOs · Multi-region · Fallback providers ·
Cost dashboards

## Humare paas kya hai / kya chahiye (apne aap se tulna)
- Backend: GitHub Actions + git + python — thoda hai, HTTP/REST server nahi.
- LLM: apna seetal-llm v3 (2M params, Hindi BPE 2000) — tokenization/transformer/KV cache
  apne code me hain; quantization/distillation nahi.
- RAG: abhi nahi — vector DB/embeddings nahi.
- Agents: night loop + kaggle agent + smartness core (loop, verify, record) — ReAct jaisa
  loop, memory (reports/*.json), tool calling (bash) hai.
- Evals: 93 unit tests + night val_ce + smoke — golden dataset aur LLM-as-judge nahi.
- System design: concurrency, fallback (CPU fallback), cost tracking nahi.
- Security: secrets GitHub me, token kabhi log nahi; prompt injection guard nahi.
- Deployment: GitHub Actions (CPU), Kaggle (GPU blocked) — vLLM/quantization nahi.
