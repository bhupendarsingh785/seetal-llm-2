#!/bin/bash
# verify.sh — harness verification: tests + smoke + dup + abhyas
set -e
set -o pipefail
cd "$(dirname "$0")"
echo "== tests"; python3 -m unittest discover -s tests 2>&1 | tail -3
echo "== v3 smoke"; python3 -m seetal_llm_v3.smoke_test 2>&1 | tail -1
echo "== duplicates"; python3 scripts/check_duplicates.py 2>&1 | head -1
echo "== abhyas"; python3 scripts/verify_abhyas.py 2>&1 | tail -1
echo "== golden eval"; python3 scripts/eval_golden.py 2>&1 | tail -2
echo "ALL VERIFY OK"
