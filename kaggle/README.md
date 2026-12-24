# Kaggle GPU — SEETAL-LLM v3 training (24 Dec 2026)

## Pehle sach (zaroori)

- **Main aapke Kaggle account me login nahi kar sakti.** Password kabhi kisi ko
  mat dijiye (mujhe bhi nahi).
- Mera sandbox **kaggle.com reach nahi kar sakta** (network allowlist me nahi) —
  isliye Kaggle API seedha yahan se nahi chala sakti.
- **Jo ho sakta hai:** poora code + notebook taiyaar hai — aap ek baar Kaggle me
  chala do, wahan **free GPU** (T4 x2, ~30 ghante/hafta) milta hai.

## Steps (5 min)

1. **Data upload** — kaggle.com → Datasets → New Dataset → file:
   `seetal-kaggle-data.zip` → naam: `seetal-data` (private rakho).
   Zip me: `corpus-open.txt`, `corpus-open-val.txt`, `tokenizer.json`,
   `hindi-*.txt` (skills).
2. **Notebook** — kaggle.com → Code → New Notebook → File → Import notebook →
   `kaggle/seetal_kaggle.ipynb` (ya cells copy karo).
3. **Settings (right panel)** — Accelerator: **GPU T4 x2** (ya P100);
   Internet: **ON**.
4. **Add Input** → `seetal-data`.
5. **(optional) Secrets** — Add-ons → Secrets → `GITHUB_TOKEN` (repo write pat)
   → tab `--push` se result GitHub par chala jaata hai.
6. **Run all**.

## Manual commands (notebook me)

```bash
!git clone -q https://github.com/bhupendarsingh785/seetal-llm-2.git
%cd seetal-llm-2
!pip install -q tokenizers
!python kaggle/seetal_train_gpu.py --size mid --steps 20000 --batch 32 --push
```

## Sizes (params)

| size | params | kya |
|---|---|---|
| small | 0.85M | CPU wala — test |
| mid | 4.6M | pehla GPU run |
| big | 13.8M | bada model |
| big-moe | 79.8M | MoE 8 experts, top-2 |

## Result kahan aayega

- `/kaggle/working/out/model.pt` + `kaggle_report.json` (notebook output)
- ya `--push` se GitHub repo ke `reports/kaggle-<size>-*` me.
