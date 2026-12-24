# Lineage — seetal-llm (v1) ↔ seetal-llm-2 (v2)

Arjun: *"dono llm ko connect rakh taki ek baada llm ban jaye"*

## Do repo, ek parivaar

| | seetal-llm (v1) | seetal-llm-2 (v2) |
|---|---|---|
| backend | NumPy (scratch) | **PyTorch** |
| attention | MHA/GQA (numpy) | **GQA + RoPE** |
| MLP | SwiGLU (numpy) | **SwiGLU** |
| KV cache | nahi | **haan** |
| params | 388,544 | **847,000** (train) / **971,904** (grown) |
| vocab | 2000 BPE | **2000 BPE (wahi)** |
| data | `corpus-open.txt` | **wahi file** |

**Dono ek hi tokenizer aur ek hi corpus par hain** — wahi 2000 BPE,
wahi `data/corpus-open.txt` (53,389 docs) aur `corpus-open-val.txt`.

## Connection 1 — `bridge.py` (model growth)

v1 ke weights se v2 banta hai — **zero-padding se** (Net2Net idea,
Chen et al. 2016 arXiv:1511.05641):

```
v1: dim 64  heads 4  kv 1  layers 3  hidden 176
v2: dim 128 heads 8  kv 2  layers 4  hidden 192   (grown)
```

Padding theek se ki jaye to **v2 ka output v1 ke barabar** aata hai.

| kya | kaise |
|---|---|
| RoPE | v1 half-split (Llama) vs v2 interleaved → q/k ke head_dim rows **permute** |
| RMSNorm | zeros se rms छोटा hota hai → norm weight **1/√2** se scale |
| SwiGLU | v1 `w1`=linear → v2 `up` · v1 `w3`=swish → v2 `gate` |
| layout | v1 `h @ wq` (in,out) → torch `Linear` (out,in) → `.T` |
| extra layer | `o_proj = 0`, `down = 0` → block **identity** |
| lm_head | v1 me wout alag hai → `tie_weights=False` |

**Naapa:** `expand(v1)` ke logits vs v1 ke logits —
**max abs diff 0.0055 · relative 5e-4** (float32 noise). Function preserve
hua.

```python
from seetal_llm_2.bridge import expand
v2 = expand("seetal-llm/checkpoints/model.npz")   # v1 se bada v2
```

Iske baad v2 ko aage train karo — v1 ka seekha hua **kho nahi jaata**.

## Connection 2 — ek hi data pipeline

`scripts/build_corpus.py` (v2 me) = v1 ka `build_open_corpus.py` — wahi
HuggingFace datasets, wahi split.

## Connection 3 — ek hi tokenizer

Dono 2000 BPE, wahi text par train — isliye token id ka matlab dono me
**same** hai. Model A se Model B me token-level transfer ho sakta hai.

## Roadmap — "ek bada LLM"

1. ✅ v1 (numpy, 388k) — mechanics samajhne ke liye
2. ✅ v2 (torch, 847k) — RoPE + GQA + SwiGLU + KV cache
3. ✅ bridge — v1 → v2 growth (zero-padding)
4. ✅ **grown model trained** (v1 ke weights se, 971,904 params) —
   val loss 3.477 → **3.231** (ppl 32.4 → 25.3), 3000 steps
5. ✅ **big model** (dim 256, layers 8, 4,972,800 params) — 3000 steps
   val 7.641 → **3.330** (ppl 27.9) · 677s
   ⚠️ 3000 steps me grown (971k, 3.231) se thoda peeche — 5M params ko
   zyada steps chahiye (undertrained)
6. ✅ data 6.26 MB → **14.3 MB** (hinglish 151k + wiki 2k docs)
