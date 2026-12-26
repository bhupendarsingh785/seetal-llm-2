# Kaggle agent — SEETAL

Poora report: `docs/KAGGLE-AGENT.md` (PDF bhi bana tha: seetal-kaggle-agent.pdf)

## Chalane ka tarika
`kaggle/task.txt` me likho: `status` | `quota` | `push` — phir push karo.
Workflow `kaggle-agent.yml` -> `kaggle/agent.py` chalega.

## Files
- `agent.py` — agent ka dimaag (status, quota, push + 6h guard + log)
- `task.txt` — button
- `kernel2/` — active kernel (singh7850/seetal-gpu-v2)
- `kernel/` — purana kernel (seetal-gpu-train, ab use nahi)
- `seetal_train_gpu.py` — GPU training script
- `data/seetal-kaggle-data.zip` — dataset zip (4.8 MB)

## Niyam
- Token kabhi print/log me nahi (GitHub secret KAGGLE_API_TOKEN).
- Push ek hi baar; fail ho to ruk jao.
- 6 ghante me dobara push nahi (agent guard).
