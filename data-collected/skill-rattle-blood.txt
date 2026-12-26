# Rattle + Blood — do nayi programming languages (17–20 Dec 2026)

Source: user video (50 s, English transcript) + GitHub API + web (TheNewStack, devops.com,
flaviocopes, dev.to, blood-lang.org, anthropics/rattle README).

## Video ne kya kaha
- "Ek hafte me do nayi programming languages — IT industry me kya ho raha hai?"
- **17 Dec — Anthropic ne Rattle launch kiya**: Rust jaisi language jo code ko **mathematically
  prove** karti hai sahi hai (sirf test nahi).
- **20 Dec — Anomaly (OpenCode wale) ne Blood launch kiya** (B-L-O-O-D): nayi systems language,
  C/Rust/C++ ka competitor. **Memory safety, garbage collector nahi**, lifetime annotations nahi.
  Native code + WebAssembly; web server, database, UI tools bhi.
- Video 16 lakh views, GitHub par 10,000+ stars.
- "Blood abhi sirf early alpha hai — experiment karo, seekho, **par naukri mat chhodo**."
- Sawaal: Rattle, Blood, ya purani Java/Python?

## Verified (27 Dec 2026, GitHub API)
| | Rattle | Blood |
|---|---|---|
| repo | anthropics/rattle | anomalyco/blood |
| stars | **33,484** | **13,315** |
| forks | 2,842 | 510 |
| created | 17 Dec 2026 | 12 Dec 2026 |
| license | Apache-2.0 | MIT |
| status | research preview, not security audited | early pre-alpha, no backward compat before 1.0 |

### Rattle (Anthropic)
- Rust-like, **dependently typed**; contracts: `requires` / `ensures` AnTT (proof assistant) me likhe jaate hain.
- Proof obligations MIR par; verified backend theorem ko x86-64 Linux executable tak le jaata hai.
- Goals: correctness (end-to-end), fast compile (Rust se 10x tez debug builds ka aim, <100ms incremental),
  fast binaries (verified O3 backend, LLVM O3 jaisa).
- Demos: verified zlib (libdeflate se ~1.5x fast), verified ray tracer, verified compiler demo.
- Limits (README khud kehta hai): sirf x86-64 Linux; front-end trusted (proved nahi); AnTT unverified;
  x86/Linux model tested, proved nahi; resource exhaustion/timing/side-channel proofs nahi;
  final rattle executable verified nahi; **production me mat use karo**.

### Blood (Anomaly)
- Systems language → native code + WebAssembly. No GC, no lifetime parameters (`view str`).
- Ownership compile-time: `f(x)` read borrow, `f(mut x)` exclusive, `f(move x)` ownership.
- Incremental checks: 3.6M lines me 1-line change ~0.2s; `blood test` unchanged tests skip.
- Services: function apni services (fs, clock) list karti hai → tests me replace ho sakti hain.
- Property-based testing + model checking (`verify` library) + structured concurrency (`fork`, scope).
- `@derive` se JSON, CLI, HTTP code generate; native UI library built-in.
- Limits: ownership checker me known gaps (kuch unsafe programs accept karta hai), crypto/TLS unaudited,
  contracts runtime checks (formal proof nahi), 1.0 se pehle kuch stable nahi.

## SEETAL ke liye seekh
1. **Contract-first** — function ke `requires`/`ensures` likhna (humara golden eval + tests wahi idea hain).
2. **Evidence = proof/test**, "lagta hai sahi hai" nahi (Rattle ka pura point).
3. **Ownership jaisa discipline** — ek value ka ek owner, `view`/`mut`/`move` (humare code me bhi clarity).
4. **Incremental checks** — poora suite har baar nahi; badle hue hisse pehle (0.2s idea).
5. **Services injectable** — test me fs/clock replace ho sake (humara plugin registry / dependency injection).
6. **Naya language = experiment, production nahi** — jaise video ne kaha: naukri mat chhodo.
