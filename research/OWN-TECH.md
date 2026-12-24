# SEETAL ki apni technology — research + design (24 Dec 2026)

Arjun: *"hamen thoda alag chalna hai inse, unse bhi advance karke... apne liye
ek aisi technology create karo jo bade infrastructure ke bina use-level ka
kaam kar sake... quantum physics, entropy ko acche se samjho... andar tak
khoja karo har chij ek-ek chij ko."*

---

## 1. Deep research — 5 directions jo bade infra ke bina chalte hain

### A. Entropy — model ki "shak" ka naap

| paper | kya |
|---|---|
| TokenRouter (EMNLP 2026) | entropy detector se token-level routing SLM↔LLM — 99% accuracy, bade model ke 56–76% tokens |
| Semantic entropy, SLM (arXiv 2609.20824) | **token-level entropy SLM me andhi hai** — 91% me near zero, sahi/galat dono me. Semantic entropy (kai sample → meaning cluster → entropy) hi kaam karta hai; routing se +22% (cross-family) |
| EDRM (arXiv 2605.22873) | early entropy dynamics se route: Direct / Standard / CoT — **16–55% token bachat**, training-free |
| ET-IEU (arXiv 2612.08911) | MoE experts ki intrinsic uncertainty se routing |
| Quantum tensor network UQ (ICLR 2026) | semantic **Rényi entropy** + quantum tensor network se hallucination pakadna |

**Sabak:** entropy se pata chalta hai *kahan* compute kharch karna hai.
Chhote model me token-level entropy kaam nahi karta → **semantic entropy**
(kai sample ka meaning-mel) chahiye.

### B. Test-time compute — chhota model, zyada soch

| paper | kya |
|---|---|
| **T1** (ICLR 2026) | tool-integrated verification: **Llama-3.2 1B, T1 ke saath, Llama-3.1 8B se aage** (MATH) — memorization tools ko do, verify SLM kare |
| **s1** (Stanford) | $50, 26 min, 16×H100 — 1000 curated (Q, reasoning, answer) se Qwen2.5-32B fine-tune; "budget forcing" — "Wait" likh ke soch lambi karo |
| Select to Think (arXiv 2604.26940) | SLM ke top-K candidates me LLM ka pasand 95% baar hota hai → sirf re-rank karwao |
| Prompt-Level Distillation (ACL 2026) | fine-tune nahi — teacher ke reasoning patterns ko system prompt me |

**Sabak:** chhota model **soch** ke + **tools** se bada model hara sakta hai.

### C. Looped transformer — weights share, layers dobara

| paper | kya |
|---|---|
| GLM-5.4 (Z.ai, Nov 2026) | 28 layers × 2 iterations → "2T–3T level" (750B scale) |
| BabyLM 2026 weight-tied loop | 50M model, loop 2× → val_bpb 1.3222 → **1.3175**, bina naye params; par training 1.71× lambi |
| "How much is one recurrence worth?" | φ = 0.46 — ek loop ≈ 0.46 naye block ke barabar |
| DeepLoop (arXiv 2607.13491) | looped model ke liye residual scaling — α=√(2N), β=1/√(8N) |
| Shared Memory in Looped Transformers | loop ka KV cache — memory ka problem |

**Sabak:** loop = **parameter efficiency** (compute nahi) — chhote model
ke liye sahi.

### D. LFM2 (Liquid AI) — edge-first hybrid

- 16 layers me 6 GQA + 3 conv block, SwiGLU, RMSNorm, RoPE, QK-Norm
- hardware-in-the-loop search → "minimal hybrid" hi best
- **gated short convolution** (conv k=3) zyadatar layers + thode GQA
- 350M–8.3B; LFM2-8B-A1B MoE 1.5B active; **distilled from LFM1-7B**
- CPU par 2× tez transformer se

**Sabak:** bade infra ke bina — **conv + thode attention** hybrid.

### E. Quantum-inspired (jo asli me kaam ka hai)

- quantum tensor network UQ → semantic Rényi entropy se hallucination
- density matrix attention (H-DMAtt) → von Neumann entropy se diagnostics
- "artificial entanglement" (LoRA updates ka entanglement entropy)
- quantum randomness se sampling (QATS)

**Sabak:** "quantum" yahan **maths** hai — density matrix / entropy.
Quantum hardware nahi chahiye. Humare liye: **entropy = shak ka naap**.

---

## 2. SEETAL ki apni technology — 3 cheezein jo hum banayenge

Humara scale: 4.97M params, 1 CPU, 2 GB RAM. Bade model se 500,000× chhota.
Isliye hum **wahi** banayenge jo chhote scale par kaam karta hai:

### ① Entropy-Gated Loop (humara idea)

Looped block (weights share) + **token-level entropy gate**:
- token confident (entropy kam) → ek hi pass
- token mushkil (entropy zyada) → **dobara loop**

Ye looped transformer (C) + entropy routing (A) ka jod hai — dono papers
alag-alag hain, jod kisi ne nahi kiya (chhote scale par).
Fayda: average compute kam, mushkil token par zyada soch.

### ② Tool-verified generation (T1 ka hamara version)

Humare paas **278 verified formula** hain (physics 106, chemistry 77,
mathx 95 — sab selftest ke saath).
- model formula ka jawab de → **formula bank se verify** → galat ho to
  dusra candidate
- T1 paper: 1B model isse 8B ko hara deta hai

### ③ Semantic-entropy self-check (chhote model ke liye)

Token entropy SLM me andhi hai (paper). Isliye:
- 3-5 sample lo → meaning cluster → semantic entropy
- entropy zyada → "pata nahi" bolo ya tool se check karo

---

## 3. Kya abhi karna hai (plan)

| # | kaam | halat |
|---|---|---|
| 1 | `loops` option model me — weight-tied block × 2 | next |
| 2 | entropy-gated loop — token entropy se loop count | next |
| 3 | tool-verified generation — 278 formula bank se | next |
| 4 | ablation — loop ka fayda (val loss) naapo | next |

**Naapa jayega — jo fayda nahi dega wo nahi rahega.**

---

## 4. Ablation ka natija (24 Dec 2026) — jo naapa

**Looped transformer (`loops=2`, weight-tied), 500 steps, dim 128, 4 layers:**

| loops | val loss | ppl | time |
|---|---|---|---|
| 1 | **4.2447** | 69.7 | 22s |
| 2 | 4.7422 | 114.7 | 35s |

**loops=2 kharab raha.** Ye research se match karta hai — GLM-5.4 blog:
*"looped models trained from scratch still lag behind unshared models under
the same pre-training compute budget"* — isliye unhone **pehle se trained
base** ko loop me adapt kiya. BabyLM ka bhi same: loop se parameter
efficiency milti hai, compute efficiency nahi (training 1.71× lambi).

**Sabak:** loop from-scratch hamare budget par nahi. Agar loop karna hai to
pehle normal model train karo, phir loop me adapt karo (GLM-5.4 ka tareeka).

**Entropy gate:** trained model (847k) ki per-token entropy 0.29–4.19
(mean 2.61) — vary karti hai, to gate lag sakta hai. `forward_adaptive()`
bana hai + test hai (31 tests pass).

**Kya bacha:** tool-verified generation (②) — 278 formula bank se verify.

---

## Sources

- TokenRouter — aclanthology.org/2026.findings-emnlp.1891
- Semantic entropy SLM — arXiv:2609.20824
- EDRM — arXiv:2605.22873
- Quantum tensor network UQ — ICLR 2026 (proceedings.iclr.cc)
- T1 tool-integrated verification — ICLR 2026
- s1: Simple Test-Time Scaling — Stanford (arXiv)
- Select to Think — arXiv:2604.26940
- Looped transformer — GLM-5.4 blog (z.ai/blog/glm-5.4), BabyLM 2026,
  arXiv:2604.21106 (φ=0.46), DeepLoop arXiv:2607.13491
- LFM2 — arXiv:2511.23404
