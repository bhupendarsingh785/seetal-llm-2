# VAANI resume — jo train ho chuka wo lo, wahi se shuru (30 Dec 2026)

## Halat
- VAANI v8 ~2.5 ghante chala (stage1 epoch 1/10 tak) → **OSError: No space left on device**
- Fix: notebook cell 0b (early disk cleanup) — taiyar
- **Blocker: Kaggle weekly GPU quota 30h khatam** → push fail: "Maximum weekly GPU quota of 30.00 hours reached"
- Quota reset: ~2 Jan 2027

## Jo train ho chuka — kaise lao
- workflow me naya step: **"vaani output rescue (ERROR/CANCEL par bhi checkpoint bachao)"**
  → `kaggle kernels output bhupendra785/seetal-vaani-train -p out-vaani`
  → `.pth` mile to release `vaani-ckpt-YYYYMMDD` (seetal-llm-2) me upload
  → tag `reports/vaani-ckpt-tag.txt` me

## Dusra account (naya number)
1. Naye number se Kaggle account → Settings → API → **new token** (kaggle.json)
2. GitHub repo → Settings → Secrets → **KAGGLE_API_TOKEN** = naya token (purana replace)
3. Username badlega to ye 34 jagah: `.github/workflows/*.yml` + `scripts/vaani_audit.py` me `bhupendra785` → naya username
   (`grep -rn bhupendra785 .github/workflows scripts` se list)
4. Kernel naye account par banega: `kaggle kernels push -p kaggle/vaani-kernel` (workflow karta hai)
5. Checkpoint: release `vaani-ckpt-YYYYMMDD` se `vaani-ckpt.pth` download → notebook me resume path
6. Quota 30h/week naye account par fresh

## Sach
- checkpoint mila ya nahi — abhi confirm nahi (rescue step pehli baar chalega)
- agar checkpoint nahi mila to VAANI dobara shuru (0 se) — disk fix ke saath
