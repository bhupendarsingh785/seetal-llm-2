# Training recipe — duniya bhar ke open LLM reports se (2 Jan 2027)

## Kya seekha (sources)
| Source | Country | Lesson |
|---|---|---|
| **Smol Training Playbook** (HuggingFace) | France/US | SmolLM3 3B on **100B tokens**: AdamW (β 0.9/0.95), wd 0.1, clip 1.0, **WSD schedule**, **lr 2e-4** (1e-4 slow, 3e-4 unstable), global batch **2.36M tokens**. Muon/AdEMAMix se diverge risk. |
| **MobileLLM-R1** (arXiv 2509.24945) | US (Meta) | Sub-billion reasoner: pre-train **2T tokens × 2 phases**, bs 16, seq 2k, **lr 4e-3**, 500k steps; mid-train 100B tokens lr 3.6e-4; SFT lr 5e-6; **KD from Llama-3.1-8B** |
| **IMU-1** (arXiv 2602.02522) | — | Small LM sample-efficient pre-train: **WSD** ya cosine; stable-phase LR = **55% of peak**; 2D params wd 0.0039, 1D params 0 |
| **Kimi K3** (arXiv 2607.24653) | China (Moonshot) | **cosine + 1% warmup**, wd 0.1, Per-Head Muon |
| **Llama-3.2-1B from scratch** (ilsao) | — | 1B student on **6B tokens**: NorMuon + AdamW + **online KD from Llama-3.2-3B teacher** → PPL 12.40 (KD se 3.94% better) |
| **Qwen3-0.6B reproduction** | China (Alibaba) | bit-exact reproduction study — controlled attribution |
| **Unveiling Secret Recipe SFT** (arXiv 2412.13337) | — | SFT LR: **2e-5 sabse achha** (bahut se benchmarks par) |

## Chinchilla rule (Hoffmann 2022)
**~20 tokens per parameter** compute-optimal. Hamare paas:
- 65M model → **1.3B tokens** chahiye (20×65M)
- Abhi: **~15M tokens** → **1 token/param** = **20× kam**

## Hamara config vs recipe
| | Hamara (large60) | Recipe |
|---|---|---|
| lr | 3e-4 | 2e-4 (SmolLM3 3B) — 65M ke liye 3e-4 theek |
| schedule | cosine | WSD ya cosine dono chalte hain |
| batch | 32 × 256 = **8,192 tokens/step** | 2.36M tokens (3B) — chhote model me chhota batch theek |
| steps | 8,000 → **65M tokens** | tokens/param ≥ 20 chahiye |
| SFT lr | 1e-4 | 2e-5 (SFT ke liye kam) |

## Hamare liye action
1. **Data**: 15M → **1.3B tokens** (65M model ke liye Chinchilla) — abhi 20× kam
2. **SFT lr** 1e-4 → **2e-5** (research: sabse achha)
3. **WSD schedule** option add karo (mid-run extend kar sakte hain)
4. **KD (distillation)** — bade teacher se chhote student (Llama-3.2-1B study: 3.94% PPL better)
5. Batch 8,192 tokens/step theek hai chhote model ke liye
