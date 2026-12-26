# ECC Money Playbook — 30 business skills, andar tak (26 Dec 2026)

Source: data-collected/ecc/skills/*/SKILL.md (full text repo me hai).
Har skill: kya + rules + steps. Ye ECC ka apna tarika hai paise/ops ka.

## 1. Product validate (kya banayein)
### product-lens
- Kya: Validate the why before building through four product diagnostics — a YC-style product diagnostic that produces PRODUCT-BRIEF.md with a go/no-go recommendation, a founder review scoring product-market-fit signals, a user
- Steps: 1. Who is this for? (specific person, not "developers") | 2. What's the pain? (quantify: how often, how bad, what do they do today?) | 3. Why now? (what changed that makes this possible/necessary?)

## 2. Market research (kis liye, kaun competitor)
### market-research
- Kya: Conduct market research, competitive analysis, investor due diligence, and industry intelligence with source attribution and decision-oriented summaries. Use when the user wants market sizing, competitor comparisons, fun
- Steps: 1. Every important claim needs a source. | 2. Prefer recent data and call out stale data. | 3. Include contrarian evidence and downside cases.

### benchmark-methodology
- Kya: "Score a scoped competitor set into comparable profile cards: nine weighted dimensions (positioning, voice, visual craft, offer packaging, evidence, enterprise-readiness, thought leadership, pricing, client tension) with
- Steps: 1. **Positioning clarity & distinctiveness** (18%) — Is the studio's position | 2. **Brand voice / verbal distinctiveness** (15%) — Does the copy have an | 3. **Visual identity & site craft** (15%) — Quality and ownership of the visual

### research-ops
- Kya: Evidence-first current-state research workflow for ECC. Use when the user wants fresh facts, comparisons, enrichment, or a recommendation built from current public evidence and any supplied local context.
- Rules: do not answer current questions from stale memory when fresh search is cheap | separate: | sourced fact

### osint-investigation
- Kya: Sparse-clue OSINT investigation methodology for extracting overlooked leads, connecting fragmented evidence, and testing explanations across sources. Use for multi-step CTF challenges, image/video geolocation, event reco
- Steps: 1. Keep King's Garden and Riverside Square as candidates; copied captions are | 2. The cheapest falsifier is spatial: King's Garden's supplied map has no road | 3. Riverside's supplied alternate view matches the notch; its map reproduces the

## 3. Brand (kaun ho, kaise bolte ho)
### brand-discovery
- Kya: Run a structured, resumable multi-session brand identity interview across 8 modules (purpose, positioning, audience, personality, voice, narrative, founder tension) using laddering, 5 Whys, and projective techniques, per
- Steps: 1. **Check for prior progress.** Look for an existing set of module files | 2. **Read the current module file** if one is in progress, and scan its Raw | 3. **Report to the user** in two or three sentences: which module we are

### brand-voice
- Kya: Build a source-derived writing style profile from real posts, essays, launch notes, docs, or site copy, then reuse that profile across content, outreach, and social workflows. Use when the user wants voice consistency wi
- Rules: fake curiosity hooks | "not X, just Y" | "no fluff"
- Steps: 1. recent original X posts and threads | 2. articles, essays, memos, launch notes, or newsletters | 3. real outbound emails or DMs that worked

## 4. Content / marketing (log tak kaise pahuncho)
### marketing-campaign
- Kya: End-to-end marketing campaign planning and execution. Covers audience research, positioning, campaign angle definition, landing page copy, email sequences, social posts, ad copy, short-form video scripts, and content cal
- Rules: "game-changing", "revolutionary", "world-class", "cutting-edge" | "In today's competitive landscape" | fake urgency not backed by a real deadline
- Steps: 1. Define positioning before writing any copy. All copy flows from the angle. | 2. Research the audience before assuming you know their language or fears. | 3. Each deliverable must serve one clear purpose in the campaign arc.

### content-engine
- Kya: Create platform-native content systems for X, LinkedIn, TikTok, YouTube, newsletters, and repurposed multi-platform campaigns. Use when the user wants social posts, threads, scripts, content calendars, or one source asse
- Rules: "In today's rapidly evolving landscape" | "game-changer", "revolutionary", "cutting-edge" | "here's why this matters" unless it is followed immediately by something concrete
- Steps: 1. Start from source material, not generic post formulas. | 2. Adapt the format for the platform, not the persona. | 3. One post should carry one actual claim.

### crosspost
- Kya: Multi-platform content distribution across X, LinkedIn, Threads, and Bluesky. Adapts content per platform using content-engine patterns. Never posts identical content cross-platform. Use when the user wants to distribute
- Steps: 1. Do not publish identical copy across platforms. | 2. Preserve the author's voice across platforms. | 3. Adapt for constraints, not stereotypes.

### article-writing
- Kya: Write articles, guides, blog posts, tutorials, newsletter issues, and other long-form content in a distinctive voice derived from supplied examples or brand guidance. Use when the user wants polished written content long
- Steps: 1. Lead with the concrete thing: artifact, example, output, anecdote, number, screenshot, or code. | 2. Explain after the example, not before. | 3. Keep sentences tight unless the source voice is intentionally expansive.

### seo
- Kya: Audit, plan, and implement SEO improvements across technical SEO, on-page optimization, structured data, Core Web Vitals, and content strategy. Use when the user wants better search visibility, SEO remediation, schema ma
- Steps: 1. Fix technical blockers before content optimization. | 2. One page should have one clear primary search intent. | 3. Prefer long-term quality signals over manipulative patterns.

### x-api
- Kya: X/Twitter API integration for posting tweets, threads, reading timelines, search, and analytics. Covers OAuth auth patterns, rate limits, and platform-native content posting. Use when the user wants to interact with X pr
- Steps: 1. Pull recent original posts when voice matching matters | 2. Build or reuse a `VOICE PROFILE` | 3. Generate content with `content-engine` in X-native format

## 5. Leads & outreach (customer/investor)
### lead-intelligence
- Kya: AI-native lead intelligence and outreach pipeline. Replaces Apollo, Clay, and ZoomInfo with agent-powered signal scoring, mutual ranking, warm path discovery, source-derived voice modeling, and channel-specific outreach 
- Steps: 1. Pull user's X following list and LinkedIn connections | 2. For each high-signal target, check for shared connections | 3. Apply the `social-graph-ranker` model to score bridge value

### email-ops
- Kya: Evidence-first mailbox triage, drafting, send verification, and sent-mail-safe follow-up workflow for ECC. Use when the user wants to organize email, draft or send through the real mail surface, or prove what landed in S
- Rules: draft first unless the user clearly asked for a live send | never claim a message was sent without a real Sent-folder or client-side confirmation | do not switch sender accounts casually; choose the account that matches the project and recipient

### investor-outreach
- Kya: Draft cold emails, warm intro blurbs, follow-ups, update emails, and investor communications for fundraising. Use when the user wants outreach to angels, VCs, strategic investors, or accelerators and needs concise, perso
- Rules: "I'd love to connect" | "excited to share" | generic thesis praise without a real tie-in
- Steps: 1. Personalize every outbound message. | 2. Keep the ask low-friction. | 3. Use proof instead of adjectives.

### operator-approval-loop
- Kya: Operator approval contract with internal filing notices for agent-drafted outbound messages, hashed drafts, epoch-keyed decisions, durable delivery claims and receipts, and a pre-draft baseline gate. Use when an agent dr
- Steps: 1. Clean inputs. Strip control characters, collapse whitespace in single-line | 2. Run the baseline gate (below). It may refuse the filing. | 3. Hash the draft text with sha256. The hash prefix goes into the summary so

## 6. Revenue & billing (paise andar kaise aayein)
### finance-billing-ops
- Kya: Evidence-first revenue, pricing, refunds, team-billing, and billing-model truth workflow for ECC. Use when the user wants a sales snapshot, pricing comparison, duplicate-charge diagnosis, or code-backed billing reality i
- Rules: distinguish live data from saved snapshots | separate: | revenue fact

### customer-billing-ops
- Kya: Operate customer billing workflows such as subscriptions, refunds, churn triage, billing-portal recovery, and plan analysis using connected billing tools like Stripe. Use when the user needs to help a customer, inspect s
- Rules: Never expose secret keys, full card details, or unnecessary customer PII in the response | Do not refund blindly; first classify the issue | Distinguish among:
- Steps: 1. restore self-serve management | 2. fix duplicate or broken billing state | 3. refund only the affected charge or duplicate

### agent-payment-x402
- Kya: Add x402 payment execution to AI agents with per-task budgets, spending controls, and non-custodial wallets. Supports Base through agentwallet-sdk, X Layer through OKX Payments / OKX Agent Payments Protocol, and Solana p
- Steps: 1. Install or reference the current `okx/onchainos-skills` repository. | 2. Use `skills/okx-agent-payments-protocol/SKILL.md` as the dispatcher. | 3. Treat `skills/okx-x402-payment/SKILL.md` as a deprecated compatibility alias, not as the canonical skill.

### metric-reconciliation
- Kya: Reconcile two reports that disagree on the same metric before anyone acts on either number. Use when two dashboards, exports, APIs, or agent summaries show different values for the same metric (revenue, signups, orders, 

### ecc-tools-cost-audit
- Kya: Evidence-first ECC Tools burn and billing audit workflow. Use when investigating runaway PR creation, quota bypass, premium-model leakage, duplicate jobs, or GitHub App cost spikes in the ECC Tools repo.
- Steps: 1. stop automatic PR multiplication | 2. stop quota bypass | 3. stop premium leakage

### investor-materials
- Kya: Create and update pitch decks, one-pagers, investor memos, accelerator applications, financial models, and fundraising materials. Use when the user needs investor-facing documents, projections, use-of-funds tables, miles
- Steps: 1. inventory the canonical facts | 2. identify missing assumptions | 3. choose the asset type

## 7. Data, trading & ops (extra paisa + system)
### data-scraper-agent
- Kya: Build a fully automated AI-powered data collection agent for any public source — job boards, prices, news, GitHub, sports, anything. Runs on a schedule, enriches data with a free LLM (Gemini Flash), stores results in Not
- Steps: 1. **What to collect:** "What data source? URL / API / RSS / public endpoint?" | 2. **What to extract:** "What fields matter? Title, price, URL, date, score?" | 3. **How to store:** "Where should results go? Notion, Google Sheets, Supabase, or local file?"

### prediction-market-oracle-research
- Kya: Research prediction markets as data sources or oracle signals for products, agents, dashboards, and corporate decision intelligence. Use for source-grounded analysis of market-implied probabilities, caveats, and integrat
- Rules: Do not treat market prices as objective truth. | Do not provide investment advice or trading recommendations. | Separate venue mechanics, liquidity, incentives, and resolution rules from the
- Steps: 1. Define the decision the signal is meant to inform. | 2. Find relevant markets, events, tags, and venues. | 3. Record market-implied probabilities with timestamps and source links.

### prediction-market-risk-review
- Kya: Review prediction-market, basket, oracle, and trading-agent workflows for compliance, safety, data-quality, privacy, and execution risk. Use before any workflow handles venue auth, user portfolio data, API keys, or trade
- Steps: 1. scope reviewed | 2. pass/warn/fail findings | 3. blocked actions

### ito-baskets
- Kya: Read-only Itô basket and prediction-market data skill. Index the live basket catalog, compare a basket against user-supplied research or a watchlist, build a source-grounded market brief, or draft a non-executable planni
- Steps: 1. **Index** — browse the live basket catalog, basket detail, or market | 2. **Compare** — deterministic gap analysis of a basket against user-supplied | 3. **Brief** — source-grounded market intelligence: events, venues,

### llm-trading-agent-security
- Kya: Security patterns for autonomous trading agents with wallet or transaction authority. Covers prompt injection, spend limits, pre-send simulation, circuit breakers, MEV protection, and key handling. Use when an autonomous

### enterprise-agent-ops
- Kya: Operational controls for long-lived or cloud-hosted agent systems — runtime lifecycle (start, pause, stop, restart), observability (logs, metrics, traces), least-privilege safety scopes and kill switches, and rollout/rol
- Steps: 1. runtime lifecycle (start, pause, stop, restart) | 2. observability (logs, metrics, traces) | 3. safety controls (scopes, permissions, kill switches)

### growth-log
- Kya: Write growth log entries that extract reusable patterns from completed work — root cause, transferable rule, and a recognizable signal — instead of diary-style event narration, with a 4-8 sentence template and merge-dupl
- Steps: 1. State what happened in one sentence | 2. Ask "why?" iteratively until you reach root cause (usually 3-5 whys) | 3. Generalize: "What class of problem is this?" (not "Chrome 128 bug" but "browser default change breaking existing beha

## Paise ka poora loop (ek line me)
product-lens -> market-research -> brand -> content -> leads -> outreach -> billing -> metric-reconciliation -> growth-log

