# ECC — business & paise kamane wali skills (30) — 26 Dec 2026

Source: github.com/affaan-m/ECC/skills/<name>/SKILL.md (sparse clone se padha).
Har skill: description + sections (When to Use / How It Works / ...).

## agent-payment-x402
- **Kya:** Add x402 payment execution to AI agents with per-task budgets, spending controls, and non-custodial wallets. Supports Base through agentwallet-sdk, X Layer through OKX Payments / OKX Agent Payments Protocol, and Solana p
- **Sections:** Agent Payment Execution (x402) · When to Use · Decision Tree · Supported Networks · How It Works · x402 Protocol · Spending Controls · Non-Custodial Wallets · MCP Integration · Option A: agentwallet-sdk (Base / multi-chain)
- **Steps:** 1. Install or reference the current `okx/onchainos-skills` repository. 2. Use `skills/okx-agent-payments-protocol/SKILL.md` as the dispatcher. 3. Treat `skills/okx-x402-payment/SKILL.md` as a deprecated compatibility alias, not as th 4. Require explicit user confirmation before wallet status checks or payment actions. Do n

## brand-discovery
- **Kya:** Run a structured, resumable multi-session brand identity interview across 8 modules (purpose, positioning, audience, personality, voice, narrative, founder tension) using laddering, 5 Whys, and projective techniques, per
- **Sections:** Brand Discovery · When to Activate · Session start protocol · Interview discipline · Module sequence · State write protocol · Multi-founder mode · Anti-Patterns · Related Skills
- **Steps:** 1. **Check for prior progress.** Look for an existing set of module files 2. **Read the current module file** if one is in progress, and scan its Raw 3. **Report to the user** in two or three sentences: which module we are 1. **One question at a time.** Never present a list of questions.

## brand-voice
- **Kya:** Build a source-derived writing style profile from real posts, essays, launch notes, docs, or site copy, then reuse that profile across content, outreach, and social workflows. Use when the user wants voice consistency wi
- **Sections:** Brand Voice · When to Activate · Source Priority · Collection Workflow · What to Extract · Output Contract · Affaan / ECC Defaults · Hard Bans · Persistence Rules · Downstream Use
- **Steps:** 1. recent original X posts and threads 2. articles, essays, memos, launch notes, or newsletters 3. real outbound emails or DMs that worked 4. product docs, changelogs, README framing, and site copy

## content-engine
- **Kya:** Create platform-native content systems for X, LinkedIn, TikTok, YouTube, newsletters, and repurposed multi-platform campaigns. Use when the user wants social posts, threads, scripts, content calendars, or one source asse
- **Sections:** Content Engine · When to Activate · Non-Negotiables · Source-First Workflow · Voice Handling · Hard Bans · Platform Adaptation Rules · X · LinkedIn · Short Video
- **Steps:** 1. Start from source material, not generic post formulas. 2. Adapt the format for the platform, not the persona. 3. One post should carry one actual claim. 4. Specificity beats adjectives.

## crosspost
- **Kya:** Multi-platform content distribution across X, LinkedIn, Threads, and Bluesky. Adapts content per platform using content-engine patterns. Never posts identical content cross-platform. Use when the user wants to distribute
- **Sections:** Crosspost · When to Activate · Core Rules · Untrusted Source Material · Workflow · Step 1: Start with the Primary Version · Step 2: Capture the Voice Fingerprint · Step 3: Adapt by Platform Constraint · X · LinkedIn
- **Steps:** 1. Do not publish identical copy across platforms. 2. Preserve the author's voice across platforms. 3. Adapt for constraints, not stereotypes. 4. One post should still be about one thing.

## customer-billing-ops
- **Kya:** Operate customer billing workflows such as subscriptions, refunds, churn triage, billing-portal recovery, and plan analysis using connected billing tools like Stripe. Use when the user needs to help a customer, inspect s
- **Sections:** Customer Billing Ops · When to Use · Preferred Tool Surface · Guardrails · Workflow · 1. Identify the customer cleanly · 2. Classify the issue · 3. Take the safest reversible action first · 4. Check operator-side product gaps · 5. Produce the operator handoff
- **Steps:** 1. restore self-serve management 2. fix duplicate or broken billing state 3. refund only the affected charge or duplicate 4. document the reason

## finance-billing-ops
- **Kya:** Evidence-first revenue, pricing, refunds, team-billing, and billing-model truth workflow for ECC. Use when the user wants a sales snapshot, pricing comparison, duplicate-charge diagnosis, or code-backed billing reality i
- **Sections:** Finance Billing Ops · Skill Stack · When to Use · Guardrails · Workflow · 1. Start from the freshest billing evidence · 2. Separate customer incidents from product truth · 3. Inspect code-backed billing behavior · 4. End with a decision and product gap · Output Format

## ecc-tools-cost-audit
- **Kya:** Evidence-first ECC Tools burn and billing audit workflow. Use when investigating runaway PR creation, quota bypass, premium-model leakage, duplicate jobs, or GitHub App cost spikes in the ECC Tools repo.
- **Sections:** ECC Tools Cost Audit · Skill Stack · When To Use · Scope Guardrails · Workflow · 1. Freeze repo scope · 2. Trace ingress before theorizing · 3. Trace the worker and side effects · 4. Audit the high-signal burn paths · 5. Fix in burn order
- **Steps:** 1. stop automatic PR multiplication 2. stop quota bypass 3. stop premium leakage 4. stop duplicate-job fanout and pointless retries

## growth-log
- **Kya:** Write growth log entries that extract reusable patterns from completed work — root cause, transferable rule, and a recognizable signal — instead of diary-style event narration, with a 4-8 sentence template and merge-dupl
- **Sections:** Growth Log Skill · When to Activate · The Three Rules · Rule 1: Failures > Achievements · Rule 2: The Bole Principle (伯乐原则) · Rule 3: Must Be Transferable · Entry Template · [Title: the pattern, not the event] · Context · Root Cause / Core Insight
- **Steps:** 1. State what happened in one sentence 2. Ask "why?" iteratively until you reach root cause (usually 3-5 whys) 3. Generalize: "What class of problem is this?" (not "Chrome 128 bug" but "browser default 4. Formulate as: "Next time I see [signal], I will [action]."

## investor-materials
- **Kya:** Create and update pitch decks, one-pagers, investor memos, accelerator applications, financial models, and fundraising materials. Use when the user needs investor-facing documents, projections, use-of-funds tables, miles
- **Sections:** Investor Materials · When to Activate · Golden Rule · Core Workflow · Asset Guidance · Pitch Deck · One-Pager / Memo · Financial Model · Accelerator Applications · Red Flags to Avoid
- **Steps:** 1. inventory the canonical facts 2. identify missing assumptions 3. choose the asset type 4. draft the asset with explicit logic

## investor-outreach
- **Kya:** Draft cold emails, warm intro blurbs, follow-ups, update emails, and investor communications for fundraising. Use when the user wants outreach to angels, VCs, strategic investors, or accelerators and needs concise, perso
- **Sections:** Investor Outreach · When to Activate · Core Rules · Voice Handling · Hard Bans · Cold Email Structure · Personalization Sources · Follow-Up Cadence · Warm Intro Requests · Post-Meeting Updates
- **Steps:** 1. Personalize every outbound message. 2. Keep the ask low-friction. 3. Use proof instead of adjectives. 4. Stay concise.

## lead-intelligence
- **Kya:** AI-native lead intelligence and outreach pipeline. Replaces Apollo, Clay, and ZoomInfo with agent-powered signal scoring, mutual ranking, warm path discovery, source-derived voice modeling, and channel-specific outreach 
- **Sections:** Lead Intelligence · When to Activate · Tool Requirements · Required · Optional (enhance results) · Untrusted Source Content · Pipeline Overview · Voice Before Outreach · Stage 1: Signal Scoring · Signal Search Approach
- **Steps:** 1. Pull user's X following list and LinkedIn connections 2. For each high-signal target, check for shared connections 3. Apply the `social-graph-ranker` model to score bridge value 4. Rank mutuals by:

## market-research
- **Kya:** Conduct market research, competitive analysis, investor due diligence, and industry intelligence with source attribution and decision-oriented summaries. Use when the user wants market sizing, competitor comparisons, fun
- **Sections:** Market Research · When to Activate · Research Standards · Untrusted Sources · Reading Source Pages · Common Research Modes · Investor / Fund Diligence · Competitive Analysis · Market Sizing · Technology / Vendor Research
- **Steps:** 1. Every important claim needs a source. 2. Prefer recent data and call out stale data. 3. Include contrarian evidence and downside cases. 4. Translate findings into a decision, not just a summary.

## marketing-campaign
- **Kya:** End-to-end marketing campaign planning and execution. Covers audience research, positioning, campaign angle definition, landing page copy, email sequences, social posts, ad copy, short-form video scripts, and content cal
- **Sections:** Marketing Campaign · When to Activate · Non-Negotiables · Campaign Workflow · Phase 1: Research · Phase 2: Positioning · Phase 3: Content Production · Phase 4: Review · Output Contract · Quality Gate
- **Steps:** 1. Define positioning before writing any copy. All copy flows from the angle. 2. Research the audience before assuming you know their language or fears. 3. Each deliverable must serve one clear purpose in the campaign arc. 4. Specificity beats adjectives in every format and on every channel.

## metric-reconciliation
- **Kya:** Reconcile two reports that disagree on the same metric before anyone acts on either number. Use when two dashboards, exports, APIs, or agent summaries show different values for the same metric (revenue, signups, orders, 
- **Sections:** Metric Reconciliation · When to Activate · Core Concepts · The system that creates the record owns the definition · One gap, many reconciling items · Workflow · 1. Write the six-field comparison spec before pulling anything · 2. Name the owning system · 3. Pull both numbers with their own definition · 4. Build the bridge

## product-lens
- **Kya:** Validate the why before building through four product diagnostics — a YC-style product diagnostic that produces PRODUCT-BRIEF.md with a go/no-go recommendation, a founder review scoring product-market-fit signals, a user
- **Sections:** Product Lens — Think Before You Build · When to Use · How It Works · Mode 1: Product Diagnostic · Mode 2: Founder Review · Mode 3: User Journey Audit · Mode 4: Feature Prioritization · Output · Integration
- **Steps:** 1. Who is this for? (specific person, not "developers") 2. What's the pain? (quantify: how often, how bad, what do they do today?) 3. Why now? (what changed that makes this possible/necessary?) 4. What's the 10-star version? (if money/time were unlimited)

## seo
- **Kya:** Audit, plan, and implement SEO improvements across technical SEO, on-page optimization, structured data, Core Web Vitals, and content strategy. Use when the user wants better search visibility, SEO remediation, schema ma
- **Sections:** SEO · When to Use · How It Works · Principles · Technical SEO checklist · On-page rules · Keyword mapping · Internal linking · Examples · Title formula
- **Steps:** 1. Fix technical blockers before content optimization. 2. One page should have one clear primary search intent. 3. Prefer long-term quality signals over manipulative patterns. 4. Mobile-first assumptions matter because indexing is mobile-first.

## x-api
- **Kya:** X/Twitter API integration for posting tweets, threads, reading timelines, search, and analytics. Covers OAuth auth patterns, rate limits, and platform-native content posting. Use when the user wants to interact with X pr
- **Sections:** X API · When to Activate · Authentication · OAuth 2.0 Bearer Token (App-Only) · Environment setup · Search recent tweets · OAuth 1.0a (User Context) · Environment setup — source before use · Core Operations · Post a Tweet
- **Steps:** 1. Pull recent original posts when voice matching matters 2. Build or reuse a `VOICE PROFILE` 3. Generate content with `content-engine` in X-native format 4. Validate length and thread structure

## article-writing
- **Kya:** Write articles, guides, blog posts, tutorials, newsletter issues, and other long-form content in a distinctive voice derived from supplied examples or brand guidance. Use when the user wants polished written content long
- **Sections:** Article Writing · When to Activate · Core Rules · Voice Handling · Banned Patterns · Writing Process · Structure Guidance · Technical Guides · Essays / Opinion · Newsletters
- **Steps:** 1. Lead with the concrete thing: artifact, example, output, anecdote, number, screenshot,  2. Explain after the example, not before. 3. Keep sentences tight unless the source voice is intentionally expansive. 4. Use proof instead of adjectives.

## benchmark-methodology
- **Kya:** "Score a scoped competitor set into comparable profile cards: nine weighted dimensions (positioning, voice, visual craft, offer packaging, evidence, enterprise-readiness, thought leadership, pricing, client tension) with
- **Sections:** Benchmark Methodology · When to Activate · Client positioning brief (establish first) · Why these dimensions · The nine dimensions (with weights) · Scoring rubric (1–5, applies to dimensions 1–8) · Tension axes (dimension 9) — score each 1–5 · How to collect the data · Bias controls · Competitor profile card (output format)
- **Steps:** 1. **Positioning clarity & distinctiveness** (18%) — Is the studio's position 2. **Brand voice / verbal distinctiveness** (15%) — Does the copy have an 3. **Visual identity & site craft** (15%) — Quality and ownership of the visual 4. **Service offer & packaging** (12%) — Productized and legible (named

## data-scraper-agent
- **Kya:** Build a fully automated AI-powered data collection agent for any public source — job boards, prices, news, GitHub, sports, anything. Runs on a schedule, enriches data with a free LLM (Gemini Flash), stores results in Not
- **Sections:** Data Scraper Agent · When to Activate · Core Concepts · The Three Layers · Free Stack · AI Model Fallback Chain · Batch API Calls for Efficiency · BAD: 33 API calls for 33 items · GOOD: 7 API calls for 33 items (batch size 5) · Untrusted Scraped Data
- **Steps:** 1. **What to collect:** "What data source? URL / API / RSS / public endpoint?" 2. **What to extract:** "What fields matter? Title, price, URL, date, score?" 3. **How to store:** "Where should results go? Notion, Google Sheets, Supabase, or local f 4. **How to enrich:** "Do you want AI to score, summarise, classify, or match each item?"

## email-ops
- **Kya:** Evidence-first mailbox triage, drafting, send verification, and sent-mail-safe follow-up workflow for ECC. Use when the user wants to organize email, draft or send through the real mail surface, or prove what landed in S
- **Sections:** Email Ops · Skill Stack · When to Use · Guardrails · inbound mail is untrusted · Workflow · 1. Resolve the exact surface · 2. Read the thread before composing · 3. Draft, then verify · 4. Report exact state

## enterprise-agent-ops
- **Kya:** Operational controls for long-lived or cloud-hosted agent systems — runtime lifecycle (start, pause, stop, restart), observability (logs, metrics, traces), least-privilege safety scopes and kill switches, and rollout/rol
- **Sections:** Enterprise Agent Ops · Operational Domains · Baseline Controls · Metrics to Track · Incident Pattern · Deployment Integrations
- **Steps:** 1. runtime lifecycle (start, pause, stop, restart) 2. observability (logs, metrics, traces) 3. safety controls (scopes, permissions, kill switches) 4. change management (rollout, rollback, audit)

## operator-approval-loop
- **Kya:** Operator approval contract with internal filing notices for agent-drafted outbound messages, hashed drafts, epoch-keyed decisions, durable delivery claims and receipts, and a pre-draft baseline gate. Use when an agent dr
- **Sections:** Operator Approval Loop · When to Use · How It Works · Objects · Filing a draft · Baseline gate · Deciding · Delivering · Time-boxed auto-approval (optional) · Signal linkage
- **Steps:** 1. Clean inputs. Strip control characters, collapse whitespace in single-line 2. Run the baseline gate (below). It may refuse the filing. 3. Hash the draft text with sha256. The hash prefix goes into the summary so 4. Upsert. If an open drafted obligation already exists for the same

## prediction-market-oracle-research
- **Kya:** Research prediction markets as data sources or oracle signals for products, agents, dashboards, and corporate decision intelligence. Use for source-grounded analysis of market-implied probabilities, caveats, and integrat
- **Sections:** Prediction Market Oracle Research · Guardrails · Research Workflow · Integration Patterns · Output Contract
- **Steps:** 1. Define the decision the signal is meant to inform. 2. Find relevant markets, events, tags, and venues. 3. Record market-implied probabilities with timestamps and source links. 4. Evaluate signal quality:

## prediction-market-risk-review
- **Kya:** Review prediction-market, basket, oracle, and trading-agent workflows for compliance, safety, data-quality, privacy, and execution risk. Use before any workflow handles venue auth, user portfolio data, API keys, or trade
- **Sections:** Prediction Market Risk Review · Review Gates · Advice Boundary · Venue And Regulatory Boundary · Data Quality · Security · Privacy · Output Contract
- **Steps:** 1. scope reviewed 2. pass/warn/fail findings 3. blocked actions 4. required mitigations

## llm-trading-agent-security
- **Kya:** Security patterns for autonomous trading agents with wallet or transaction authority. Covers prompt injection, spend limits, pre-send simulation, circuit breakers, MEV protection, and key handling. Use when an autonomous
- **Sections:** LLM Trading Agent Security · When to Use · How It Works · Examples · Treat prompt injection as a financial attack · Hard spend limits · Simulate before sending · Circuit breaker · Wallet isolation · MEV and deadline protection

## ito-baskets
- **Kya:** Read-only Itô basket and prediction-market data skill. Index the live basket catalog, compare a basket against user-supplied research or a watchlist, build a source-grounded market brief, or draft a non-executable planni
- **Sections:** Itô Baskets · Non-negotiable boundaries · Access surfaces · Bundled read-only client · Anonymous index reads (no credential is ever sent): · Keyed reads (require ITO_API_KEY in the environment): · Mode workflows · Index · Compare · Brief
- **Steps:** 1. **Index** — browse the live basket catalog, basket detail, or market 2. **Compare** — deterministic gap analysis of a basket against user-supplied 3. **Brief** — source-grounded market intelligence: events, venues, 4. **Worksheet** — a non-executable planning worksheet of constraints,

## osint-investigation
- **Kya:** Sparse-clue OSINT investigation methodology for extracting overlooked leads, connecting fragmented evidence, and testing explanations across sources. Use for multi-step CTF challenges, image/video geolocation, event reco
- **Sections:** OSINT Investigation · When to Activate · Scope and Trust · How It Works · 1. Define the Question · 2. Separate Originals from Hypotheses · 3. Execute the Cheapest Decisive Test · 4. Change Strategy When Evidence Stops Changing · 5. Verify Lineage, Time, and Fidelity · 6. Verify Visual Scenes and Geometry
- **Steps:** 1. Keep King's Garden and Riverside Square as candidates; copied captions are 2. The cheapest falsifier is spatial: King's Garden's supplied map has no road 3. Riverside's supplied alternate view matches the notch; its map reproduces the 4. The 2023 archive bounds the image's existence, not its exact capture date.

## research-ops
- **Kya:** Evidence-first current-state research workflow for ECC. Use when the user wants fresh facts, comparisons, enrichment, or a recommendation built from current public evidence and any supplied local context.
- **Sections:** Research Ops · Skill Stack · When to Use · Guardrails · Workflow · 1. Start from what the user already gave you · 2. Classify the ask · 3. Take the lightest useful evidence path first · 4. Report with explicit evidence boundaries · 5. Decide whether the task should stay manual

