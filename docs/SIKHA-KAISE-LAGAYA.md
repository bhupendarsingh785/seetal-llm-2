# Jo seekha, wo kahan lagaya (30 Dec 2026)

| Seekha (source) | Kahan lagaya | Kaise check hua |
|---|---|---|
| Simple machines / language / AI setup (web research) | `data/hindi-machine-gyan.txt` → bundle 208,186 | bundle 0 dups |
| GPU bhasha: SIMT/warp/CTA, memory hierarchy, tensor cores, PTX/SASS | `data/hindi-gpu-gyan.txt` → bundle; `docs/GPU-CODE-SYSTEM.md` (plan: gpu_code.py) | ledger row |
| LLM training research: MinHash dedup, 13-gram decontam, tokenizer 49k/fertility 1.46, curriculum -20% steps, P(EOS) | `data/hindi-llm-gyan.txt` → bundle | ledger row |
| Video realism: 6 prompt words + 12 badlaav | 2D: `astra-vfx/vfx/effects/realism.py` (9 effects) · 3D: `tools/vfx3d.py` (22 effects + CINEMATIC) · prompt: `data/hindi-video-realism.txt` | 2D 101/101 · 3D 27/27 |
| World models: state+action→next state, JEPA latent prediction | **`world_model.py`** — LatentWorldModel (encode 16x16 = 256-d, ridge linear predictor, predict_error vs baseline) | `tests/test_world_model.py` 4 tests; demo: test err 0.0 vs baseline 0.0599 |
| Tinker/Inkling = base model + apna data | hamara raasta: base (mid/big) + hamara bundle | — |
| Gemini 4 leak (news sach, HF repos fake) | kuch use nahi — sirf ledger note | — |

## World model kaise laga
- `encode(frame)` → 256-d embedding (16x16 gray)
- `LatentWorldModel.fit(frames)` → ridge least-squares: e_{t+1} ≈ e_t @ W + b (action optional)
- `predict_error(frames)` vs `baseline_error(frames)` (zero-order: agla = abhi wala)
- demo (periodic motion): train 0.0 · **test 0.0 vs baseline 0.0599** → baseline se behtar (caveat: periodic hai, wahi positions training me bhi aaye the = memorized transition, generalization test nahi)
- Sach: real video (physics_demo.mp4) par linear model baseline se behtar NAHI (test 0.00848 vs base 0.00093) → agla: nonlinear encoder/predictor (MLP) chahiye
