# Backend project — deep research + majbooti (26 Dec 2026)

Pehla build: URL shortener + rate limiter + job queue (stdlib only).
Uske baad audit: kya adhura / kamzor tha — aur deep research se kya add hua.

## Pehle jo adhura tha (audit)
1. **Idempotency nahi** — wahi URL dobara bhejne par naya code banta tha.
2. **Retry nahi** — fail job hamesha ke liye "error" rehta tha; koi backoff nahi.
3. **Logging/metrics nahi** — kya chal raha hai, kitni request, kitni der, pata nahi.
4. **Timeout nahi** — slow client connection pakad ke baitha reh sakta tha.
5. **Auth nahi** — koi bhi /jobs par kaam daal sakta tha.
6. **405 nahi** — PUT/DELETE par 501 aata tha.
7. **Migration nahi** — purane DB me naye column add nahi hote the.
8. **Dockerfile nahi**.

## Deep research (26 Dec 2026) — kya seekha
- **Idempotency**: wahi business operation dobara aaye to wahi result — key pehle banao,
  har retry par wahi key bhejo; receiver par durable store se dedupe karo.
- **Retry**: sirf transient failure retry karo; attempts + deadline + budget;
  **exponential backoff + full jitter** (random(0, min(cap, base*2^n))) — warna
  thundering herd; max attempts ke baad **dead letter**.
- **429**: Retry-After header ko floor maano; chhota mat karo.
- **Timeout**: har attempt par timeout zaroori — warna worker phas jaata hai.
- **At-least-once delivery**: worker crash ho to wahi job dobara aata hai —
  isliye operation idempotent hona chahiye.

## Ab kya add hua
| Fix | Kaise |
|---|---|
| Idempotent shorten | urls(url) par UNIQUE index; `get_by_url` → wahi code, `existing: true` |
| Retry + backoff + jitter | jobs me `attempts`, `next_run_at`; `backoff_seconds()`; 3 attempts ke baad `dead` |
| Metrics | `/metrics` — requests, by_status, avg_ms, recent 10; har request record |
| Timeout | `Handler.timeout = 10` (slow client connection band) |
| Auth | `--api-key` / `App(api_key=...)` → POST /jobs par `X-API-Key` warna 401 |
| 405 | PUT/DELETE/PATCH → 405 + `Allow: GET, POST` |
| Migration | `_migrate()` — purane DB me naye column / index add |
| Docker | `backend/Dockerfile` |

## Tests
19 backend tests (pehle 13): idempotent shorten (unit + HTTP), backoff range,
retry→dead flow, metrics, 401/201 auth, 405. Kul suite: 114 tests.

## Abhi bhi baaki (agle round)
- Postgres (SQLite se aage) · Redis cache · webhooks · SSE/WebSocket ·
  per-route rate limits · request ID + structured JSON logs · load test.

## Upgrade roadmap (blueprint — PDF: seetal-backend-blueprint.pdf)
| Phase | Kaam | Exit gate |
|---|---|---|
| P0 | structured logs + request ID; per-route rate limit; GET /urls pagination; URL TTL | naye tests pass; log me request id |
| P1 | Postgres + migration script; Redis cache for /stats | tests Postgres par bhi pass |
| P2 | JWT auth (signup/login) + webhooks + SSE job status | auth tests; webhook delivery test |
| P3 | load test (k6/ab) + latency SLO; docker build CI me | p95 latency number; image build pass |

## P0 overlay audit (26 Dec 2026) — doosre AI ka ZIP

Source: seetal_backend_p0_upgrade.zip + SEETAL_Backend_P0_Upgrade_Audit_Report.pdf.
Check: zip ke 10 tests pass; hidden instruction / limit wali koi baat nahi mili.
Achha kya tha (adopt kiya):
- Atomic claim (BEGIN IMMEDIATE) + running state + claim token + lease + expired lease recovery.
- Atomic URL create-or-get (idempotency race band).
- Bounded rate-limit store (max_keys, idle TTL, LRU) + per-route limiter config.
- X-Request-ID + structured JSON request log + metrics correlation.
- /urls?limit=&offset= pagination, ttl_seconds, expiry filtering, delete_expired_urls().
- Stricter body validation (Content-Length, size, UTF-8, JSON object), hmac.compare_digest.
- WAL + busy_timeout + indexes; migration duplicate-URL case documented (non-unique index).

Overlay me 2 bug mile — fix kiye:
1. `recover_expired_jobs()` attempts nahi badhata tha -> crash-loop wala job infinite retry
   (kabhi dead nahi). Fix: `max_attempts` param — attempts+1, max par dead.
2. Claim kho jaane par `finish_job`/`retry_job` RuntimeError phenkte the -> `run_once` raise ->
   worker thread mar jaata. Fix: `_settle()` RuntimeError nigal leta hai.

Behaviour change: unknown job kind -> PermanentJobError -> seedha dead (pehle retry hota tha).
Purana test isi hisaab se update kiya.
Tests: backend 19 -> 31, total 126 OK.

## Remaining weaknesses — check (26 Dec 2026)
Fixed this round: v3 checkpoint ab RNG state + scaler state save karta hai aur save atomic hai
(tmp -> os.replace) — resume ke baad wahi random stream (tests/test_checkpoint.py, 3 test).
Ab bhi baaki (blueprint paste-1-31 ke phases):
- C Model Gateway (provider-neutral interface + adapters) — nahi bana
- D Agent Runtime (DAG scheduler, durable checkpoints) — nahi bana
- E Knowledge/Research (hybrid retrieval, evidence graph) — nahi bana
- F Multimodal (vision/audio/video pipelines) — nahi bana
- G Production hardening (load/chaos tests, observability) — adhura
- ai-engineer aur bio-computing datasets abhi train nahi hue (rotation me hain)
- Kaggle GPU abhi bhi account-level blocked (nvidia-smi missing)
