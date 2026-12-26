#!/bin/bash
# init.sh — session start: env + state check (harness lifecycle ka pehla step)
set -e
cd "$(dirname "$0")"
echo "== harness init =="
python3 --version
git rev-parse --abbrev-ref HEAD 2>/dev/null || true
git log -1 --oneline 2>/dev/null || true
echo "== state =="
[ -f reports/night-state.json ] && cat reports/night-state.json && echo
python3 - <<'PY'
import json, os
p = "reports/night-log.json"
log = json.load(open(p)) if os.path.exists(p) else []
print("night rounds:", len(log), "| last:", (log[-1].get("when"), log[-1].get("dataset")) if log else None)
fl = json.load(open("feature_list.json")) if os.path.exists("feature_list.json") else {}
inprog = [f["id"] for f in fl.get("features", []) if f.get("status") == "in_progress"]
print("in_progress:", inprog)
PY
echo "== deps =="
python3 -c "import torch; print('torch', torch.__version__)"
echo "== agla: ./verify.sh | progress.md padho =="
