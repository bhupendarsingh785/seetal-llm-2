# backend/ — SEETAL ka pehla backend (URL shortener + rate limiter + job queue)

Video ke "Backend" area ka build project. Stdlib only — koi dependency nahi.

    python3 -m backend.app --port 8000 --db backend.sqlite3

## Routes
| Method | Path | Kya |
|---|---|---|
| GET | /health | {"ok", "urls", "jobs"} |
| POST | /shorten | {"url": "https://..."} -> 201 {"code", "short"} |
| GET | /<code> | 302 Location (hits +1) |
| GET | /stats/<code> | {"code", "url", "hits"} |
| POST | /jobs | {"kind": "square", "payload": 7} -> 201 {"id"} |
| GET | /jobs/<id> | {"id", "kind", "status", "result"} |

## Files
- `db.py` — SQLite (urls, jobs), thread-safe wrapper
- `rate_limit.py` — token bucket per IP (default 20 tokens, 2/sec) -> 429
- `queue.py` — SQLite-backed job queue + worker thread (kinds: echo, square, count)
- `app.py` — HTTP server (ThreadingHTTPServer) + routes + CLI
- tests: `tests/test_backend.py` (13 test: unit + live HTTP)

## Kya seekha (video ke concepts)
HTTP & REST · API design (status codes, JSON) · indexes (PRIMARY KEY) ·
rate limiting (token bucket) · background jobs (queue + worker) · idempotency ·
timeouts · logging. Baaki (Postgres, Redis, Docker, CI/CD) aage.
