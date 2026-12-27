# SEETAL platform capability system (27 Dec 2026)

Swag: "aise system banao ki kahin bhi logon (platforms) ka status seedha de de, baaki sab tum sambhalo."

## Pattern (adapter)
Har platform ek entry hai `scripts/platforms.py` ke `PLATFORMS` dict me:
| field | matlab |
|---|---|
| `capability` | wo platform kya deta hai (GPU, storage, deploy, repo) |
| `connect` | kaise juda hai (CLI/token/MCP/user login) |
| `check` | status kaise nikle (local function) |
| `next` | agla kadam (kis par ruka hai) |

```bash
python3 scripts/platforms.py            # sab ka status ek table me
python3 scripts/platforms.py colab      # ek platform ki detail
python3 scripts/platforms.py --json     # machine-readable
```

## Abhi ka status (27 Dec 2026)
| platform | status | capability |
|---|---|---|
| github | connected | repo + Actions (2000 min/mo CPU) |
| cloudflare | configured | Worker /chat, Pages, D1, KV |
| supabase | configured | edge probe |
| colab | notebook ready | GPU T4 16 GB — VAANI fine-tune (user login) |
| kaggle | connected via Actions (27 Dec) | 2x T4, GPU 30 h remaining (refresh 2 Jan) |
| huggingface | no token | models + ZeroGPU 5 min/din |
| indiaai | not registered | subsidised GPU hours (<5000 auto-approve) |
| nsm-param | not registered | PARAM HPC (Rs 42/card-hour academic) |

## Naya platform jodna
1. `PLATFORMS` me entry: `"name": {"capability": ..., "connect": ..., "check": lambda: ..., "next": ...}`
2. check function ko local evidence par rakho (file/env/CLI) — jhoothi status kabhi nahi.
3. Status "not registered"/"no token" bhi saaf likho — wahi agla kadam batata hai.
