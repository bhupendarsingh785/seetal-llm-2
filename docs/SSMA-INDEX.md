# SSMA module index (Self-Model & Metacognitive Architecture) — 2 Jan 2027

Sab modules `scripts/` me; tests `tests/` me; run: `python3 scripts/<name>.py --demo`.

| Module | Kaam | Test |
|---|---|---|
| `self_model.py` | verified self-model (identity, architecture, capabilities, limitations, state) — actual system se | `test_self_model.py` |
| `observation.py` | trace / span / event, structured JSON log, secret redaction | `test_observation.py` |
| `metacognition.py` | ECE calibration, withdraw delta, introspection telemetry | `test_metacognition.py` |
| `self_awareness_eval.py` | 12 verified tests (identity…adaptation) → 12/12 | `test_self_awareness_eval.py` |
| `self_learning.py` | predictive self-model (Wilson LCB, similarity, Brier) + continual learning (buffer, replay, regression) | `test_self_learning.py` |
| `global_workspace.py` | attention bottleneck: capacity, salience, refractory, diversity pruning | `test_global_workspace.py` |
| `self_perception.py` | multimodal self-perception (device status), prediction error, capability history | `test_self_perception.py` |
| `self_understanding_data.py` | Self-Understanding Dataset (confidence strata) | `test_self_understanding_data.py` |
| `train_self_understanding.py` | SFT pairs + CPU SFT (loss 1.375 → 0.6346) | `test_train_self_understanding.py` |
| `metacog_sdt.py` | meta-d′, d′, data vs model uncertainty (UA-Bench) | `test_metacog_sdt.py` |
| `behaviour_self_predict.py` | behaviour self-prediction (accuracy, discrimination, effort) | `test_behaviour_self_predict.py` |
| `awareness_bench.py` | AwarenessBench-style mini (4 dim, 12 items) → 12/12 | `test_awareness_extras.py` |
| `mechanistic_probe.py` | linear probe on hidden states (uncertainty decodable) → 0.65 | `test_awareness_extras.py` |
| `rl_self_model.py` | RL self-modeling (REINFORCE) → abs_error 0.03 | `test_awareness_extras.py` |
| `continuous_monitor.py` | schedule par khud monitoring → data/monitor-state.json | `test_continuous_monitor.py` |

## Docs
- `docs/SSMA-SELF-MODEL-2027.md` — architecture (8 engines, 12 tests, 7 training types)
- `docs/AWARENESS-WORLD-2027.md` — duniya bhar ki research (US/China/India + benchmarks) + gaps
- `docs/AI-INTELLIGENCE-2027-01-01.md` — 9 intelligence items

## Data
`data/self-model.json` · `self-understanding.jsonl` · `self-understanding-sft.txt` ·
`hindi-awareness-qa.jsonl` · `experience.jsonl` · `self-predictions.jsonl` ·
`observation-log.jsonl` · `self-perception.json` · `identity-history.jsonl` · `monitor-state.json`
