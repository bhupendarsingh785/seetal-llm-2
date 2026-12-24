# GitHub research — kya kaam ka, kya bekaar (24 Dec 2026)

Arjun: *"GitHub ko check karo, pora kuch hamare trening or seekhne ke liye
hai kya, deep research karke acche se, bekar cheezon ko mat uthana"*

## Jo mila (MIT license sab)

| repo | stars | kya | humare kaam ka? |
|---|---|---|---|
| `karpathy/nanoGPT` | 65.9k | simple GPT trainer — **ab deprecated** (Nov 2025) | haan, reference; par hamara model already isse aage (RoPE/GQA/KV cache) |
| `karpathy/llm.c` | 31.8k | C/CUDA GPT-2 | **nahi** — CUDA chahiye; CPU pehle se chal raha |
| `KellerJordan/modded-nanogpt` | 6.1k | speedrun recipe | **haan** — techniques dekhi |
| `karpathy/nanochat` | 61.5k | full stack, 8×H100 | nahi — 8×H100, ~$24/hr |
| `rasbt/LLMs-from-scratch` | 110k | book code, education | padhne ke liye achha, code nahi chahiye |

## modded-nanogpt ke techniques — ek-ek

| technique | hum karein? |
|---|---|
| **RoPE** | pehle se hai |
| **QK-Norm** | ✅ add kiya (ablation chal raha) |
| **ReLU²** MLP | ✅ add kiya — `ModelConfig.mlp="relu2"` |
| **EMA / tail weight averaging** | ✅ add kiya — `train(ema_last=N)` |
| **WSD schedule** | ✅ add kiya (IMU-1 paper se) |
| Muon optimizer | ⏳ chhod diya abhi — naya optimizer, CPU par naapa nahi; pehle AdamW baseline |
| FP8 / Flash Attention 3 | ❌ nahi — H100 chahiye |
| skip connections, multi-token prediction, sparse attention gate, ... | ❌ nahi — speedrun tricks, chhote model par verify nahi kiya |

**Rejected on purpose** — "bekar cheezon ko mat uthana":
- **FP8** — GPU-only
- **CUDA graphs** — GPU
- **Muon / NorMuon / ANVIL** — naya optimizer; pehle AdamW baseline par naapa jaye
- **nanochat** — 8×H100, hamare paas 1 CPU
- **Hashed bigram embedding 65B params** — bilkul bahar

## Sabak

Speedrun tricks **8×H100** ke liye tune hain (FP8, batch size schedule,
multi-token prediction). Chhote 847k model par unka fayda naapa nahi gaya —
isliye **jo verify hua wahi liya**: QK-Norm, ReLU², EMA, WSD.

---

## Sources

- github.com/karpathy/nanoGPT (MIT) · github.com/karpathy/llm.c (MIT)
- github.com/KellerJordan/modded-nanogpt (MIT)
- github.com/karpathy/nanochat (MIT) · github.com/rasbt/LLMs-from-scratch
- github.com/jingyaogong/minimind (Apache-2.0) · github.com/karpathy/minbpe (MIT)
