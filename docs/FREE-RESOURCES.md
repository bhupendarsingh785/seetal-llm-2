# GLOBAL FREE DIGITAL INFRASTRUCTURE — SEETAL directory (26 Dec 2026)

Source: paste-1-33 (master research prompt) + paste-2-6 (first pass) + apna verification.
Legend: ✅ = maine khud try kiya (is session) · 📄 = official docs/verified source (Dec 2026)

## 1. Website / static hosting
| Platform | Free limit (verified) | Status |
|---|---|---|
| Cloudflare Pages | 500 builds/month (1 at a time), 20,000 files, 25 MiB per file, 100 custom domains; static requests/bandwidth unlimited; Workers Functions 100k req/day 📄 | best for HTML hosting (account chahiye) |
| GitHub Pages | site ≤1 GB, soft 100 GB/month bandwidth, soft 10 builds/hour, 10 min deploy timeout; commercial/SaaS not allowed; public repo on Free plan 📄 | ⚠️ is repo me Pages create 403 (workflow token ko admin permission nahi) — repo settings se enable karna hoga |
| raw.githack.com | GitHub file ko proper content-type se deta hai | ✅ text/html, CSP nahi; `/main/` cached purana — commit-SHA URL fresh |
| jsDelivr | GitHub CDN | ✅ .html ko `text/plain` deta hai -> render nahi hota |
| Supabase Edge Function | HTML serve kiya | ✅ `text/plain` + CSP `default-src 'none'; sandbox` -> render nahi hota |
| Supabase Storage public URL | HTML upload kiya | ✅ wahi `text/plain` |
| Hugging Face Spaces (static) | free | ⚠️ space create -> rights nahi (403) |
| Replit | free app | ⚠️ create_app -> active plan chahiye |
| Netlify / Vercel / Render | free tier | 📄 (account link karna hoga; Netlify MCP ko existing siteId chahiye) |

## 2. Backend, database, storage
- Supabase Free: 500 MB DB, 5 GB egress (+5 GB cached), 1 GB storage, 50k MAU, 2 active projects,
  500k edge function invocations, max upload 50 MB, **1 hafte inactivity par pause** 📄 ✅ (project chala)
- Neon (serverless Postgres), Turso (SQLite), MongoDB Atlas, Firebase, Appwrite, PocketBase,
  Cloudflare Workers — 📄 list (doc me; try nahi kiya)

## 3. Android APK distribution (Play ke bina)
F-Droid (open-source only, inclusion policy), IzzyOnDroid, GitHub Releases, Obtainium (releases se
auto-update), itch.io. Google Play: $25 one-time. 📄

## 4. AI / ML / datasets
- Hugging Face Hub — models, datasets, Spaces 📄
- Kaggle — datasets, notebooks, free GPU quota (30h/week) 📄 ✅ (account bana; GPU account-level blocked)
- Google Colab — limited free compute 📄
- Zenodo — research files + DOI; ~50 GB/record 📄
- GitHub Actions — CPU training/CI ✅ (night training 6000 steps/round chalta hai)

## 5. File / media hosting
Internet Archive, Zenodo, HF Hub, GitHub Releases, Codeberg, itch.io (games) 📄

## 6. No-code / low-code
Appsmith, Budibase, ToolJet, n8n (Sustainable Use License — OSI open source nahi), Penpot 📄

## 7. Packages
npm, PyPI, crates.io, Packagist, Docker Hub, GitHub Packages, Maven Central 📄

## 8. Games / creative
itch.io, OpenGameArt, Sketchfab, Blender Artists, Wikimedia Commons, Internet Archive 📄

## 9. Free subdomains
github.io, pages.dev, vercel.app, netlify.app, onrender.com, Read the Docs, GitBook, Discourse 📄

## 10. ₹0 setups (jo humne banaye)
- **A. Static page (HTML)**: GitHub repo → raw.githack.com commit-SHA URL ✅ (aaj device-connect page isi se chala)
- **B. Data + API**: Supabase project (DB + edge function) ✅ (live_frames table + live-frame function)
- **C. Compute**: GitHub Actions (CPU) ✅ · Kaggle GPU ⚠️ (account-level block)
- **D. Files**: GitHub repo ✅ · HF Hub (upload) — not tried

## 11. Rules (aaj ke experience se)
- HTML hosting ke liye content-type check karo (curl -I) — `text/plain` = page source dikhega.
- Cache-busted / commit-SHA URL use karo; `/main/` purana cache de sakta hai.
- Free project pause ho sakta hai (Supabase 1 week) — activity chahiye.
- Free GPU/storage "unlimited" kabhi nahi maanna — docs ke numbers hi maano.
- Repo settings wale kaam (Pages enable) user/admin hi kar sakta hai.

## Connected — 26 Dec 2026
- Supabase: project seetal-trader (region ap-south-1 Mumbai) — DB + edge functions ✅
- Cloudflare: Pages (seetal-device), D1 database `seetal-db` (uuid 8cdc8e66-5e23-4452-a969-b247d4bced95),
  KV namespace `seetal-kv` (id 9130e1dd2b994c7285b6464efdfd2f19) ✅ (D1 select 1 ok; KV put/get ok)
- Cloudflare R2: 403 (code 10042) — R2 subscription on nahi; dashboard se enable karna padega (card).
- GitHub ✅, Hugging Face ✅ (space create rights nahi), Netlify ✅ (site chahiye), Replit ✅ (plan nahi),
  Kaggle ✅ token (GPU blocked).
- Upstash / Neon / IndiaAI portal / Colab — koi integration nahi; user ke account/API key se hi judega.

## D1 / KV setup — 26 Dec 2026
- D1 `seetal-db`: table `notes` (id, ts, kind, text, meta) + index idx_notes_kind;
  1 seed note (kind=decision); SELECT verified -> id 1.
- KV `seetal-kv`: key `seetal:config` = {"version":1,"owner":"swag","notes":"d1 seetal-db"} — GET verified.
- Baaki: R2 (403 — dashboard se enable), Upstash/Neon/IndiaAI/Colab (account/API key chahiye).

## Worker API — `seetal-api` (26 Dec 2026)
https://seetal-api.seetal-sw.workers.dev

- Bindings: DB = D1 `seetal-db` (8cdc8e66-5e23-4452-a969-b247d4bced95), KV = `seetal-kv`
  (9130e1dd2b994c7285b6464efdfd2f19). workers.dev subdomain: `seetal-sw`.
- Routes (CORS `*`, OPTIONS handled):
  - GET /health -> {ok:true, name:"seetal-api", time}
  - GET /notes?limit=50 -> {notes:[{id, ts, kind, text, meta}]} (D1)
  - POST /notes {kind, text, meta} -> {ok:true, id} (insert, text max 4000)
  - GET /config -> KV `seetal:config`
- Verified via Supabase probe: /health 200; POST /notes -> id 2; GET /notes -> dono;
  GET /config -> {"version":1,"owner":"swag",...}. Test note (id 2) delete kar diya.
- Note: sandbox se workers.dev reachable nahi (egress allowlist) — verify probe se hua.

### Worker API routes — v2 (26 Dec 2026)
- GET  /health
- GET  /notes?limit=50&kind=...        (D1 list; optional kind filter)
- POST /notes {kind,text,meta}         -> {ok, id}
- GET  /notes/:id                      -> {note} / 404
- DELETE /notes/:id                    -> {ok, deleted}
- GET  /search?q=...                   -> LIKE %q% (notes)
- GET  /stats                          -> {notes, kinds:[{kind,n}]}
- GET  /kv?key=...  |  POST|PUT /kv {key, value}
- GET  /config                         -> KV seetal:config
All verified 200 via probe (POST -> id 4, /notes/4, /search, /stats, /kv put+get, DELETE deleted:1).
Note: deploy ke turant baad kuch seconds tak purana version bhi serve hota hai (propagation) —
wahi 404 ka karan tha; thoda ruk kar test karo.

### Worker auth + rate limit (26 Dec 2026)
- Auth: header `x-api-key: <token>` ya `Authorization: Bearer <token>`. Token KV `seetal:api_key` me
  (48 hex, fail-closed: key na ho to 401). `/health` public. `/kv` se `seetal:api_key` overwrite nahi (403).
- Rate limit: Cloudflare Rate Limiting binding `RATE_LIMITER` (namespace_id 1001, simple 60 req / 60s,
  per-IP, per-location approximate) -> 429 + `Retry-After: 60`.
- Verified: no key 401; wrong key 401; valid key 200 (Bearer + x-api-key dono); rotate ke baad purana
  token 401 (~60s KV propagation); 70 rapid requests -> 59x200 + 11x429.
- Docs: developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/

### SEETAL memory table — D1 `memories` (26 Dec 2026)
- Columns: id, ts, kind (fact|decision|preference|lesson), topic, content, source, confidence, tags.
  Index: idx_memories_topic, idx_memories_kind. Seed: 8 rows (4 fact, 2 lesson, 1 decision, 1 preference).
- Worker routes (auth + rate limit ke peeche):
  - GET  /memory?limit=50&topic=&kind=
  - POST /memory {kind, topic, content, source?, confidence?, tags?} -> {ok, id}
  - GET  /memory/search?q=...     (content / topic / tags LIKE)
  - GET  /memory/stats            -> {total, kinds:[{kind,n}]}
  - DELETE /memory/:id
- Verified via probe: list/topic/search/stats 200; POST id 9; DELETE deleted:1; stats total 8.
  Token rotate ke baad purana token sab jagah 401.

### SEETAL memory bhara (26 Dec 2026)
- D1 `memories`: 26 rows — 13 fact, 7 preference, 5 lesson, 1 decision.
  Topics: user, tone, safety, physics, agents, audio, repo, training, tools, platform,
  supabase, cloudflare, hosting, github, camera, testing, checkpoints, memory, bugs, d1, kaggle, worker.

### Memory audit — 26 Dec 2026
- Fixed: row 7 (D1 "grant" wali baat galat thi — wo Supabase ka case hai), row 16 (snapshot note),
  row 17 (12/14 datasets trained, 31 rounds).
- Added: worker-token rotate, blocked services (R2/Upstash/Neon/IndiaAI/Colab), pages deploy flow, docs row.
- Structure: `updated_at` column, UNIQUE index (kind,topic,content), FTS5 `memories_fts` + 3 sync triggers;
  MATCH 'camera' -> 4 hits. Total rows 30.
- Repo bug found in audit: test_no_external_network purana tha (live-frame URL add hone ke baad fail) -> fixed.

### Memory — 3 baaki kaam complete (26 Dec 2026)
- category column: prefs 7 · infra 8 · project 8 · lessons 7 (worker /memory?category=).
- review_at column: sab par 2027-03-26 (90 din); worker GET /memory/stale (abhi []).
- FTS: /memory/search ab memories_fts MATCH use karta hai (multi-word AND, mode:"fts"), error par LIKE fallback.
- GET /memory/:id -> single memory (category + review_at ke saath).
- Verified: category filter 200, fts "camera" 200 mode fts, "worker token" 200, stale [], /memory/1 -> category prefs,
  stats total 30. Token rotate ke baad purana token 401.
- Note: category update ke turant baad ek read me "" aaya tha (transient) — dobara read par sahi.

### Plugin registry → Worker (26 Dec 2026)
- D1 table `plugins`: name (PK), kind, description, version, capabilities, enabled, source, registered_at.
  Seed/sync: clock, textstats, wordcount (registry ke 3 plugins).
- Worker routes: GET /plugins · GET /plugins/:name · POST /plugins (upsert) · DELETE /plugins/:name.
- Verified via probe: list 200 (3), /plugins/textstats 200, POST testplug 200, GET testplug 200,
  DELETE deleted:1, list wapas 3; token rotate ke baad purana token 401.
