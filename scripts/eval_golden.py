#!/usr/bin/env python3
"""eval_golden.py — golden/ eval set chalao aur report banao.

golden/cases.jsonl: {"id","tag","kind","input","expect"}
kinds: prompt (prompts.render), plugin (plugin_registry call), knowledge (KnowledgeIndex.search)

    python3 scripts/eval_golden.py [--min 0.9]
Exit 1 agar pass rate < --min.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
CASES = os.path.join(ROOT, "golden", "cases.jsonl")
OUT = os.path.join(ROOT, "reports", "eval-golden.json")


def _cases():
    out = []
    for line in open(CASES, encoding="utf-8"):
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def _run_prompt(inp):
    import prompts
    return prompts.render(inp["name"], **inp.get("vars", {}))


def _run_plugin(inp):
    import plugin_registry as pr
    reg = pr.Registry()
    pr.load_dir(os.path.join(ROOT, "plugins"), reg)
    return reg.call(inp["name"], **inp.get("args", {}))


_KN = None


def _run_knowledge(inp):
    global _KN
    import knowledge as k
    if _KN is None:
        _KN = k.KnowledgeIndex.load()
    return _KN.search(inp["query"], 3)


def check(case: dict) -> tuple:
    kind = case["kind"]
    inp = case["input"]
    exp = case.get("expect", {})
    try:
        res = {"prompt": _run_prompt, "plugin": _run_plugin, "knowledge": _run_knowledge}[kind](inp)
    except Exception as e:
        return False, f"error: {str(e)[:80]}"
    if kind in ("prompt",):
        text = res if isinstance(res, str) else str(res)
        for s in exp.get("contains", []):
            if s not in text:
                return False, f"missing: {s}"
        for s in exp.get("not_contains", []):
            if s in text:
                return False, f"should not contain: {s}"
        return True, "ok"
    if kind == "plugin":
        for k2, v in exp.get("equals", {}).items():
            if res.get(k2) != v:
                return False, f"{k2}: {res.get(k2)!r} != {v!r}"
        for k2 in exp.get("has_keys", []):
            if k2 not in res:
                return False, f"missing key: {k2}"
        return True, "ok"
    if kind == "knowledge":
        top = res[0]["source"] if res else ""
        want = exp.get("top_source_contains", "")
        return (want in top), f"top={top}"
    return False, "unknown kind"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min", type=float, default=0.9)
    a = ap.parse_args(argv)
    cases = _cases()
    rows, passed = [], 0
    per_tag = {}
    for c in cases:
        ok, why = check(c)
        passed += int(ok)
        per_tag.setdefault(c["tag"], [0, 0])
        per_tag[c["tag"]][0] += int(ok)
        per_tag[c["tag"]][1] += 1
        rows.append({"id": c["id"], "tag": c["tag"], "ok": ok, "why": why})
    total = len(cases)
    rate = passed / total if total else 0.0
    rep = {"total": total, "passed": passed, "rate": round(rate, 3),
           "per_tag": {k: {"passed": v[0], "total": v[1]} for k, v in per_tag.items()},
           "cases": rows}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(rep, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"golden eval: {passed}/{total} = {rate:.0%} | per-tag: " +
          ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in per_tag.items()))
    for r in rows:
        if not r["ok"]:
            print("  FAIL", r["id"], r["why"])
    return 0 if rate >= a.min else 1


if __name__ == "__main__":
    raise SystemExit(main())
