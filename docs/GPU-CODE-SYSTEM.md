# GPU-bhasha system — plan (30 Dec 2026)

## Idea (Swag)
Ek system jo **seedha GPU ki bhasha (CUDA / PTX) me code likhe** — taaki har baar training na karni pade.
GPU kya karta hai, kaise karta hai — har chhoti-badi detail andar ho, tabhi GPU jaisa code likh payega.

## Gyan (abhi bundle me)
`data/hindi-gpu-gyan.txt` (69 lines) — 11 section:
1. GPU vs CPU · 2. thread→warp(32)→block(CTA)→grid · 3. memory hierarchy (register, shared ~228KB/SM, L1/L2, HBM, TMEM) ·
4. SIMT / warp scheduler / coalesced / bank conflict / occupancy · 5. Tensor Cores (D=A·B+C, 16×16×16, tcgen05) ·
6. PTX vs SASS (CUDA → nvcc → PTX → ptxas → SASS) · 7. kernel example · 8. tiled GEMM ·
9. roofline/fusion/TMA · 10. GPU training (forward/backward/AdamW/mixed precision/grad accum/all-reduce) ·
11. GPU code likhne ke niyam

## System (banega)
- `gpu_code.py` (agla): template se CUDA kernel generate — vector add, GEMM (tiled), softmax, layernorm
  → har kernel ka bounds check, shared memory, `__syncthreads()`, error check
- verify: compile nahi kar sakte (GPU nahi) → syntax + logic test (Python se emulate: chhote tensor par formula match)
- data: `data/hindi-gpu-gyan.txt` bundle me (208,100 lines) → model ko sikhaya jayega

## Rule
- Training abhi chal rahi hai (text + VAANI RUNNING) — usko rokna nahi, lagatar chalne dena
- GPU code tabhi "kaam karta hai" jab number ho: time (ms), GB/s, TFLOPS
