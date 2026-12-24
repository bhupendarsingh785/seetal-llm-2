# SEETAL research lab — alag

Arjun: *"research lab ko alag rakhna, jab research complete ho jaaye tab
kuchh aage kadam badhaya karna, nahin dikkat ho jayegi"*

## Niyam

1. **Yahan sirf research hai** — padhna, samajhna, likhna.
   Main code (`seetal_llm_2/`, `scripts/`) ko chhua nahi jaata.
2. **Research complete → phir code.** Jo idea research me pakka ho
   (naapa hua, source ke saath) wahi `docs/` + code me jaata hai.
3. **Har doc me**: kya mila, kahan se (source), kya humare kaam ka hai.
4. **Naapa nahi = nahi liya.**

## Lab ka dhancha (charter — `LAB-CHARTER.md`)

| hissa | kya |
|---|---|
| `LAB-CHARTER.md` | charter — departments, research engine (10 steps), verification, rules |
| `departments/` | 8 departments — AI Research, Physics, Chemistry, Mathematics, Engineering, Technology Intelligence, Security, Learning |
| `FAILED.md` | failed experiments archive |
| `verify.py` | Independent Verification Department (docs + 278 formula bank) |
| `QUEUE.md` | research queue |
| `lab.py` | toolkit |

## Kaun kaun se doc

| doc | kya |
|---|---|
| `BIG-MODEL-SCHOOL.md` | 11 labs ka study — GPT-6.3, Claude 5.6, Gemini Helium, Kimi, Sarvam... |
| `OWN-TECH.md` | apni technology ka plan — entropy-gated loop, tool-verified, semantic entropy |
| `ENTROPY-IN-BIG-MODELS.md` | entropy bade models me kaise use hoti hai |
| `GITHUB-SURVEY.md` | GitHub ka poora survey — kya lena, kya nahi |
| `GITHUB-RESEARCH.md` | modded-nanogpt se kya liya |
| `RESEARCH-UPGRADES.md` | QK-Norm/WSD/EMA research + ablation |

## Halat

| research | halat |
|---|---|
| BIG-MODEL-SCHOOL | ✅ complete |
| GITHUB-SURVEY | ✅ complete |
| ENTROPY-IN-BIG-MODELS | ✅ complete (24 Dec) |
| OWN-TECH | 🔄 plan bana; ① loop + entropy gate test ho gaya (from-scratch loop kharab), ② tool-verified bacha |

## Toolkit — `research/lab.py`

```bash
python3 research/lab.py list              # queue
python3 research/lab.py new "topic"       # naya note (template se) + queue
python3 research/lab.py done <slug>       # complete mark
python3 research/lab.py check             # docs ki sehat (title, sources, humare liye, date)
python3 research/lab.py index             # INDEX.md banao
python3 research/lab.py gh "query"        # GitHub repo search (stars, license)
python3 research/lab.py hf "query"        # HuggingFace dataset search
python3 research/lab.py wiki "title"      # Hindi Wikipedia summary
python3 research/lab.py browser           # Chromium: docs render + source links
```

`check` ke rules: title · Sources · "humare liye" · date · 500+ chars.
`QUEUE.md` — research queue (baaki/complete). `_template.md` — naya note ka format.

## Chromium — `research/browser_check.js`

`lab.py browser` ye chalata hai (puppeteer-core + Chromium 158):
1. research/*.md → ek HTML page (markdown render) → local HTTP server
2. Chromium se kholta hai → page error, h1/h2, sections, text length
3. allowlisted hosts (github.com, huggingface.co, wikipedia.org) ke URLs
   Chromium se kholta hai → status + title
4. report: `research/browser-check.json`

**Naapa (24 Dec):** docs 6 · page errors 0 · h2 40 · text 27872 ·
25 URLs (7 allowlisted checked → 200, 18 allowlist se bahar = skip)

Notes:
- proxy apna cert lagata hai → `--ignore-certificate-errors` chahiye
  (warna ERR_CERT_AUTHORITY_INVALID)
- bahar ke page ke console errors count nahi hote (sirf local render page)
- allowlist se bahar (arxiv.org, aclanthology.org) → skip, bug nahi
