# BLOCKED / NOT_EXECUTED tasks — recovery plan (27 Dec 2026)

| Task | Status | Root cause | Exact step | Kaun |
|---|---|---|---|---|
| VAANI model training | NOT_EXECUTED | GPU nahi + Colab me user ka Google login chahiye | notebook kholo → Runtime → T4 → Run all; ya IndiaAI approval (100 GPU-h) | user |
| Kaggle connected | BLOCKED | API token sandbox me nahi (GitHub secret Actions me hi rehta hai) | kaggle.com/settings → API → Create New Token → chat me paste (ya Actions se chalao) | user |
| Hugging Face | BLOCKED | token nahi | huggingface.co/settings/tokens → read token → chat me paste | user |
| Lightning AI | BLOCKED | signup + phone verify | platform.lightning.ai/sign-up | user |
| Oracle Cloud | BLOCKED | signup + card verify | cloud.oracle.com → Always Free → ARM VM | user |
| Modal | BLOCKED | signup + card | modal.com | user |
| IndiaAI | BLOCKED | registration (APAAR/DigiLocker) | compute.indiaai.gov.in → login → proposal (1–25 tareekh) | user |
| NSM PARAM | BLOCKED | institutional email registration | nsmindia.in user creation portal | user |

## Recovery order (mera suggestion)
1. **Kaggle token** (5 min, sabse aasan) → 2× T4 GPU → VAANI training possible
2. **Colab notebook** (login already hai) → T4 → same
3. HF token → models download (Kokoro/Prakriti)
4. Baaki (Lightning/Oracle/Modal/IndiaAI/NSM) — backup routes

## Har recovery ke baad
`python3 scripts/platforms.py <name>` → status badalna chahiye; `scripts/evidence_ledger.py --add ...`
