# SEETAL ka EK agent — agent.py (26 Dec 2026)

Pehle do alag agents the:
1. night agent — scripts/night_step.py + scripts/night_collect.py (rotation training + wiki data)
2. kaggle agent — kaggle/agent.py (status / quota / push)

Ab dono ek entry point se chalte hain: **agent.py** (repo root).

## Commands
| Command | Kaam |
|---|---|
| python3 agent.py night-step | agla dataset chuno, 6000 steps train karo, night-log.json me likho |
| python3 agent.py night-collect | Hindi wiki se naya quality-filtered data (wiki-extra.txt) |
| python3 agent.py night | night-step + night-collect |
| python3 agent.py kaggle status|quota|push | Kaggle agent (task.txt bhi padhta hai) |
| python3 agent.py status | dono ka haal ek JSON me |

## Kya theek kiya (merge ke waqt)
1. **Val leak** — night_step pehle val = file ke last 5% lines leta tha, par wahi file poori
   training me bhi jaati thi (val lines train me bhi). Ab 95/5 split alag file me:
   data/night-train-<name>.txt + data/night-val-<name>.txt.
2. **Fail par log** — night_step fail hone par workflow aage nahi badhta tha, isliye entry
   kabhi commit nahi hoti thi. Ab train step `continue-on-error: true`, commit step
   `if: always()`, aur ant me "fail if training failed" step.
3. **kaggle/agent.py** — main(task=None) se bhi chalta hai (unified agent se).
4. **Test** — tests/test_agent_unified.py (4 test: help, unknown cmd, split no-leak, kernel state).

## Purane files ab bhi wahin hain
scripts/night_step.py, scripts/night_collect.py, kaggle/agent.py — agent.py unhe load karta hai.
