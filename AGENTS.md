# AGENTS.md — SEETAL harness (5 subsystems)

Ye repo ka **entry point** hai. Har agent / session yahan se shuru kare.

## 1. Instructions
- Padho: ye file → `docs/AGENT.md` (agent commands) → `docs/STATUS.md` (live status)
- Harness ka loop: `docs/HARNESS-ENGINEERING.md` — plan → build → verify → fix
- Rules: jhooth nahi · bina evidence "done" nahi · keys kabhi code/chat me nahi · tests = spec

## 2. State
- `progress.md` — ab kya chal raha hai + session handoff note
- `reports/night-state.json` / `night-log.json` — night rotation state
- `reports/tasks.json` — smartness planner

## 3. Verification
- `./verify.sh` — tests + v3 smoke + duplicates + abhyas. **Bina iske "done" nahi.**
- `tests/` — 173 tests = spec

## 4. Scope
- `feature_list.json` — machine-readable scope; ek waqt me **ek** feature `in_progress`
- Har feature ka `done_when` wahan likha hai; naya feature tabhi jab purana done
- Feature list ko chhupa kar kaam adhura nahi chhodna

## 5. Session lifecycle
- **Start:** `./init.sh` — env + state check
- **End:** `progress.md` me handoff note (kya hua, agla kadam) + commit
