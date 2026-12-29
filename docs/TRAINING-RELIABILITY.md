# Training reliability — research + hamare guards (29 Dec 2026)

## Research
- Loss NaN: har step check karo; NaN par step skip (weights safe), lagataar NaN par ruk jao [cite:a5bc2de7]
- Gradient norm trend dekho: exploding (badhta) / vanishing (ghatta) [cite:5fa4daf6]
- Checkpoint: model + optimizer + scheduler + RNG + step + data cursor; load sirf complete generation [cite:99d445f8]
- Resume without optimizer state = val loss spike, thousands of steps to recover [cite:f6aaef95]
- Loss spike ke 4 class: data, optimization, numerics, systems [cite:99d445f8]
- Checkpoint validation: loss range, param stats, sample forward/backward [cite:310982e3]

## Hamare guards (abhi)
1. `seetal_llm_v3/train.py` — **NaN guard**: loss ya grad_norm non-finite → step skip, 10 lagataar → RuntimeError
2. gradient clipping 1.0 + grad_norm har eval me record
3. checkpoint: model + optimizer + scaler + step + metrics + rng_state
4. `kaggle/seetal_train_gpu.py` — SFT file na mile to **hard fail** (chup-chaap skip nahi)
5. bundle 1M char se chhota → fail
6. `scripts/kaggle_heal.py` — ERROR/CANCEL → re-push (dono kernels, max 2/din)
7. `scripts/vaani_audit.py` — VAANI log se kamiyan (adhoora stage 2, eval FAILED, no valid entries)
8. auto-dispatch — bundle sha1 badla + slot khali → training khud
