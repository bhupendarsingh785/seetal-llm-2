# GitHub survey — poora scan (24 Dec 2026)

Arjun: *"itni sare logon ne open source project bana rakhe hain, alag-alag
technology rakhi hai... tune itni jaldi check kar liya pura GitHub? 😡"*

Sahi baat thi. Pehle sirf 5 repo dekhe the. Ab **GitHub search API** se
10+ queries, ~60 repo — categories me.

## Kaise scan kiya

`api.github.com/search/repositories?q=<topic>&sort=stars` — 12 queries:
`llm train from scratch` · `hindi llm` · `indic nlp` · `moe language model` ·
`tiny llm` · `tokenizer bpe` · `llm quantization` · `1-bit llm` ·
`llm inference cpu` · `awesome llm training` · `small language model from scratch` ·
`pretraining data dedup` · `llm evaluation benchmark` · `grpo dpo small llm` ·
`llm from scratch hindi`

## 1. LLM from scratch — sabse kaam ka

| repo | ⭐ | license | kya sikhata hai |
|---|---|---|---|
| **jingyaogong/minimind** | 77.7k | Apache-2.0 | **64M LLM from scratch** — pretrain + SFT + LoRA + RL, poora pipeline |
| `FareedKhan-dev/train-llm-from-scratch` | 13.7k | MIT | data download → tokenizer → train, step-by-step |
| `karpathy/nanoGPT` | 65.9k | MIT | simple GPT trainer (deprecated Nov 2025) |
| `karpathy/nanochat` | 61.5k | MIT | full stack, 8×H100 |
| `karpathy/llm.c` | 31.8k | MIT | C/CUDA GPT-2 |
| `KellerJordan/modded-nanogpt` | 6.1k | MIT | speedrun recipe (QK-Norm, ReLU², Muon) |
| `rasbt/LLMs-from-scratch` | 110k | — | book code, education |
| `raiyanyahya/how-to-train-your-gpt` | 4.3k | — | har line commented |
| `zhanshijinwat/Steel-LLM` | 819 | — | 1B LLM, 1T tokens |
| `logitcai/tinybrain` | 647 | MIT | Chinese-first small LM from scratch, 60B-token |
| `shivendrra/SmallLanguageModel` | 178 | — | LLM cookbook from scratch |

## 2. Tokenizer

| repo | ⭐ | kya |
|---|---|---|
| `karpathy/minbpe` | 11.1k | **minimal clean BPE** — padhne ke liye best |
| `VKCOM/YouTokenToMe` | 979 | fast C++ tokenizer |
| `niieani/gpt-tokenizer` | 861 | JS BPE |
| `zurawiki/tiktoken-rs` | 416 | Rust tiktoken |

## 3. Data / dedup

| repo | ⭐ | kya |
|---|---|---|
| `haolpku/Awesome-LLM-Data-Preparation` | 14 | curated list — data preparation |
| `RUCAIBox/awesome-llm-pretraining` | 434 | pretraining data + frameworks |

## 4. Evaluation

| repo | ⭐ | kya |
|---|---|---|
| `openai/evals` | 20k | eval framework |
| `open-compass/opencompass` | 7.7k | LLM evaluation platform |
| `modelscope/evalscope` | 3.9k | evaluation toolkit |

## 5. Quantization / CPU inference

| repo | ⭐ | kya |
|---|---|---|
| **`ggml-org/llama.cpp`** | **140.5k** | CPU/GPU inference — ggml |
| `microsoft/BitNet` | 42.9k | 1-bit LLM inference |
| `bitsandbytes-foundation/bitsandbytes` | 8.6k | k-bit quantization for PyTorch |
| `microsoft/T-MAC` | 1k | low-bit inference on CPU/NPU |
| `opensetlabs/openset-llm` | 1.9k | local LLM inference on plain CPU, 8GB RAM |
| `skyzh/tiny-llm` | 5.9k | learn LLM inference system |
| `RWKV/rwkv.cpp` | 1.6k | INT4/INT5/INT8 CPU inference |

## 6. MoE

| repo | ⭐ | kya |
|---|---|---|
| `deepseek-ai/DeepSeek-MoE` | 2k | MoE architecture |
| `XueFuzhao/OpenMoE` | 1.7k | open MoE LLMs |
| `PKU-YuanGroup/MoE-LLaVA` | 2.3k | MoE for VLM |

## 7. Indic / Hindi

| repo | ⭐ | kya |
|---|---|---|
| `AI4Bharat/indicnlp_catalog` | 642 | **Indic NLP resources ka catalog** |
| `goru001/inltk` | 837 | Indic NLP toolkit |
| `anoopkunchukuttan/indic_nlp_library` | 655 | Indic NLP library |
| `AI4Bharat/Indic-BERT-v1` | 297 | BERT 11 Indic languages |
| `AIAnytime/Hindi-GPT` | 3 | Hindi LLM from scratch (PyTorch) |
| `ashishpatel26/Indian-Language-llm-model` | 3 | Hindi Llama-style, 6GB GPU |
| `atulyaai/Tantra-LLM` | 1 | Hindi-first LLM, own BPE |

## 8. Post-training / RL

| repo | ⭐ | kya |
|---|---|---|
| `hiyouga/LlamaFactory` | 76.7k | fine-tune 100+ LLMs |
| `artidoro/qlora` | 11.1k | QLoRA |
| `mbzuai-oryx/Awesome-LLM-Post-training` | 2.6k | post-training guide |

---

## Kya liya (aur kyun)

| se | kya | hamare paas |
|---|---|---|
| minimind | **intermediate = ceil(hidden·π/64)·64** | `hidden` size rule |
| minimind | `rope_theta = 1e6` (hum 1e4) | test karna baaki |
| modded-nanogpt | QK-Norm, ReLU², EMA | implement ho gaya (ablation: WSD jeeta) |
| IMU-1 paper | WSD | **default** |
| minbpe | BPE padhne ke liye | hamara HF tokenizers kaam karta hai |
| llama.cpp | CPU inference ka idea | baad me (abhi PyTorch CPU) |

## Kya NAHI liya (bekaar / bahar)

- **nanochat / llm.c / BitNet / TensorRT-LLM / sglang** — GPU chahiye
- **LlamaFactory / QLoRA / DPO / GRPO** — post-training, hamare paas 847k
  model ka pretraining hi adhura hai
- **evals frameworks** — 7.7k–20k star wale, par hamare chhote model ke
  liye overkill; hamara val loss + ppl kaafi hai abhi
- **MoE repos** — architecture padhne layak, par 847k model par MoE ka
  fayda nahi
- **Hindi-GPT / Tantra-LLM (3 star)** — chhote/adhure; ideas le sakte hain,
  code nahi

**Sabak:** GitHub par hazaron repo hain. Sab padhna nahi — **apne scale
(847k params, 1 CPU) par jo chalta hai** wahi lena.

---

## Humare liye matlab

- **Lena:** minimind ka hidden rule (`ceil(hidden·π/64)·64`), rope_theta 1e6,
  QK-Norm/ReLU²/EMA (modded-nanogpt), WSD (IMU-1), minbpe (padhne ke liye)
- **Nahi lena:** GPU-only repos, post-training, eval frameworks, MoE, 3-star repos
- **Sabak:** 847k params / 1 CPU par jo chalta hai wahi lena
