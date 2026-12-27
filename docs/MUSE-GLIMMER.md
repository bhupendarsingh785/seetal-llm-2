# Muse Glimmer 1.5 (Meta) — test note (27 Dec 2026)

Video claim: "Meta ne Muse Glimmer 1.5 free kar diya — 30B model, offline chalta hai" → **sach hai**.
Source: Hugging Face `meta-models/Muse-Glimmer-1.5-30B` · license Apache 2.0 · gated: False (bina key download)
Downloads: 74,938 (base) · 1,864,719 (GGUF) — 27 Dec 2026

## Model (HF se verified)
- 30B dense, 52 layers, hidden 6656, 32 heads, 2 KV heads (GQA), intermediate 19968, vocab 202,048
- Context: 1,048,576 tokens · dtype bf16
- Multimodal: text + image + video (vision encoder ViT-G/14 ~1.8B)
- Chat format: Muse Spark Open (reasoning effort levels, commentary, parallel tool calls)

## Checkpoints aur size (download karne se pehle jaano)
| Checkpoint | Size | Kiske liye |
|---|---|---|
| BF16 | 59.6 GB | vLLM/SGLang/Transformers, fine-tune |
| GGUF (INT4 Q4_K) | 19.2 GB (text 15.7 + mmproj 1.7 + dflash 1.9) | llama.cpp, CPU/GPU |
| NVFP4 | 17.4 GB | Blackwell GPU |
| INT4 packed | 18.2 GB | research |
| DFlash2 draft | 5.5 / 1.9 / 1.8 GB | speculative decoding |

## Hamara test (aaj, sandbox)
- tokenizer.json (28 MB) download + load → **works** (vocab 202048)
- config.json: 30B dense, 1M context, bf16 ✓
- chat_template.jinja: HF transformers helpers chahiye (plain jinja me render nahi hota)
- **Run nahi kar sakte**: sandbox RAM 1.5 GB (GGUF Q4 ke liye ~16-20 GB chahiye; BF16 60 GB)
- Kaggle T4 x2 (30 GB VRAM) kar sakta hai — par Kaggle GPU abhi blocked (alag issue)
- Colab T4 16 GB: GGUF Q4 ~15.7 GB → tight, try karna hoga

## Hamare liye kaam ka?
- Apache 2.0 → weights apne paas rakh sakte hain (koi lock nahi)
- 30B multimodal + 1M context → teacher model for data generation, coding/agentic kaam
- Par: hamara hardware (1.5 GB sandbox) abhi nahi chala sakta — pehle GPU route chahiye
