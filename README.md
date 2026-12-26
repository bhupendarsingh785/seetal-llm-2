# seetal-llm-2

SEETAL-LLM ka **v2** — PyTorch-native multilingual (Hindi / Hinglish) language model.

v1 = [`seetal-llm`](https://github.com/bhupendarsingh785/seetal-llm) (NumPy reference).
v2 = yeh — PyTorch, RoPE + GQA + SwiGLU + KV cache.

**Dono jude hue hain** — `seetal_llm_2/bridge.py` v1 ke weights se v2 "grow"
karta hai (zero-padding, function-preserving). Dekho `docs/LINEAGE.md`.

## v3 — uncapped transformer

`seetal_llm_v3/` — v3 package (NTK RoPE · SDPA · sliding window · sparse MoE ·
entropy-gated loops · MTP · BPB). Dekho `docs/V3.md`.
`python3 -m unittest tests.test_v3` · `python3 -m seetal_llm_v3.smoke_test`

- `seetal_llm_shared.py` — RMSNorm/SwiGLU ek jagah (v2+v3, koi duplicate nahi)
- `scripts/check_duplicates.py` — duplicate check (0 hona chahiye)
- `scripts/train_v3.py` · `scripts/generate_v3.py` — v3 train/generate
- `scripts/build_dashboard.py` → `docs/dashboard.html` · `node scripts/browser_check.js` (Chromium)

## Kya hai

| | |
|---|---|
| model | `seetal_llm_2/model.py` — RMSNorm · RoPE · GQA · SwiGLU · KV cache |
| tokenizer | `seetal_llm_2/tokenizer.py` — ByteLevel BPE (HuggingFace `tokenizers`) |
| train | `seetal_llm_2/train.py` — AdamW · warmup+cosine · grad clip · val loss |
| bridge | `seetal_llm_2/bridge.py` — v1 → v2 model growth |
| data | `scripts/build_corpus.py` — HuggingFace open datasets |

## Chalane ka tarika

```bash
# corpus (HuggingFace open data -> clean -> document-level split)
python3 scripts/build_corpus.py

# train
python3 scripts/train.py --steps 3000

# tests
python3 -m unittest discover -s tests
```

## Research lab — alag repo

Research lab ab apni repo me hai: **WorldResearchLab**
https://github.com/bhupendarsingh785/WorldResearchLab

`research/` folder yahan se hata diya gaya hai (wahan transfer ho gaya).

## Data (open, license ke saath)

| dataset | license | kitna |
|---|---|---|
| `mgks/hindi-text-corpus-24M-cleaned` (sample) | CC BY-NC 4.0 | 8,029 docs |
| `findnitai/english-to-hinglish` | Apache-2.0 | 60,000 sentences |

`data/corpus-open.txt` 6.26 MB (53,389 docs) · `corpus-open-val.txt` 718 KB.
**Data git me nahi** — gitignored.

## Models (24 Dec 2026)

| model | params | val loss | ppl |
|---|---|---|---|
| v2 small (dim 128, 4 layers) | 846,976 | 3.261 | 26.1 |
| **grown from v1** (bridge) | 971,904 | **3.231** | **25.3** |
| big (dim 256, 8 layers) | 4,972,800 | 3.330 | 27.9 |

Corpus: 14.3 MB train (145,537 docs) — Hindi + Hinglish + Hindi Wikipedia.
Big model 3000 steps me undertrained hai (grown se peeche).

## Honest note

Chhote model, chhota corpus — **baseline hai, competence ka saboot nahi**.

## Behaviour training (24 Dec 2026)

- `scripts/build_behaviour.py` → `data/hindi-behaviour.txt` (12 sections, 65 lines)
- `python3 scripts/train_varnmala.py --data data/hindi-behaviour.txt --out checkpoints/behaviour.pt --steps 3000 --max-seq 128`
- eval: `python3 scripts/eval_varnmala.py --ckpt checkpoints/behaviour.pt --data data/hindi-behaviour.txt --marker "—" --all-lines` → **65/65 = 100%**
- docs: `docs/BEHAVIOUR.md` · tests: `tests/test_behaviour.py`

## Kaggle GPU

- `kaggle/README.md` — steps (5 min)
- `kaggle/seetal_kaggle.ipynb` — notebook
- `kaggle/seetal_train_gpu.py` — GPU training (sizes: small/mid/big/big-moe)
- data: `seetal-kaggle-data.zip` → Kaggle Dataset `seetal-data`

## Platform modules (status.py ka PLATFORM section)

| Module | Kya |
|---|---|
| `model_gateway.py` | provider-neutral LLM gateway (local-first, circuit breaker, retries) |
| `agent_runtime.py` | DAG agent runtime (topo, JSON checkpoint, resume) |
| `knowledge.py` | BM25 + char-trigram knowledge search |
| `multimodal.py` | image stats, video probe/frames, audio → text |
| `plugin_registry.py` | everything-is-a-plugin registry (tool/provider/skill/hook) |
| `vision.py` | vision perception v1.1 — motion → blobs → tracks → scene graph → stationary |
| `smartness.py` | 9-step loop + calibration metrics |
| `agent.py` | ek agent entry point (night-step, night-collect, kaggle, status) |

Check: `python3 status.py` (PLATFORM line) · `python3 scripts/integration_check.py` (ALL OK)
Harness: `AGENTS.md` · `./init.sh` · `./verify.sh` · `feature_list.json` · `progress.md`
