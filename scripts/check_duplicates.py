#!/usr/bin/env python3
"""check_duplicates.py — repo me duplicate code dhundho (qualified names).

    python3 scripts/check_duplicates.py

v2 (seetal_llm_2) aur v3 (seetal_llm_v3) ab ek hi LLM hain — same kaam
do jagah na ho. Ye script qualified name (Class / Class.method / func)
se compare karta hai (difflib similarity >= 0.5) aur duplicate batata hai.
"""
from __future__ import annotations

import ast
import difflib
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKGS = ["seetal_llm_2", "seetal_llm_v3"]
THRESH = 0.5


def _collect(pkg: str):
    """qualified name -> (file, source segment)"""
    out = {}
    base = os.path.join(ROOT, pkg)
    for f in sorted(os.listdir(base)):
        if not f.endswith(".py"):
            continue
        p = os.path.join(base, f)
        src = open(p, encoding="utf-8").read()
        try:
            t = ast.parse(src)
        except SyntaxError:
            continue
        for n in t.body:
            if isinstance(n, ast.ClassDef):
                seg = ast.get_source_segment(src, n) or ""
                out.setdefault(n.name, []).append((f"{pkg}/{f}", seg))
                for m in n.body:
                    if isinstance(m, ast.FunctionDef):
                        mseg = ast.get_source_segment(src, m) or ""
                        out.setdefault(f"{n.name}.{m.name}", []).append(
                            (f"{pkg}/{f}", mseg))
            elif isinstance(n, ast.FunctionDef):
                seg = ast.get_source_segment(src, n) or ""
                out.setdefault(n.name, []).append((f"{pkg}/{f}", seg))
    return out


def main():
    a, b = _collect(PKGS[0]), _collect(PKGS[1])
    dups = []
    for name in sorted(set(a) & set(b)):
        for pa, sa in a[name]:
            for pb, sb in b[name]:
                r = difflib.SequenceMatcher(None, sa, sb).ratio()
                if r >= THRESH:
                    dups.append((name, pa, pb, round(r, 2)))
    print(f"duplicate defs (similarity >= {THRESH}): {len(dups)}")
    for n, pa, pb, r in dups:
        print(f"  {n:24s} {pa:24s} <-> {pb:24s} sim {r}")
    return 1 if dups else 0


if __name__ == "__main__":
    raise SystemExit(main())
