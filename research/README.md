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
```

`check` ke rules: title · Sources · "humare liye" · date · 500+ chars.
`QUEUE.md` — research queue (baaki/complete). `_template.md` — naya note ka format.
