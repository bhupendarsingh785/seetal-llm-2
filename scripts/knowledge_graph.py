#!/usr/bin/env python3
"""knowledge_graph.py — repo ka graph: files, scripts, docs, data, platforms + edges.

    python3 scripts/knowledge_graph.py            # stats
    python3 scripts/knowledge_graph.py --json
Output: reports/knowledge-graph.json
"""
from __future__ import annotations

import ast
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(p):
    try:
        return open(p, encoding="utf-8", errors="ignore").read()
    except OSError:
        return ""


def build():
    nodes, edges = {}, []

    def node(nid, kind, **kw):
        if nid not in nodes:
            nodes[nid] = {"id": nid, "kind": kind, **kw}

    scripts = []
    for d in ("scripts", "."):
        base = os.path.join(ROOT, d)
        if not os.path.isdir(base):
            continue
        for f in sorted(os.listdir(base)):
            if f.endswith(".py"):
                p = os.path.join(base, f)
                rel = os.path.relpath(p, ROOT)
                scripts.append(rel)
                node(rel, "script")

    docs = []
    dd = os.path.join(ROOT, "docs")
    if os.path.isdir(dd):
        for f in sorted(os.listdir(dd)):
            if f.endswith(".md"):
                rel = "docs/" + f
                docs.append(rel)
                node(rel, "doc")

    data_files = []
    ddir = os.path.join(ROOT, "data")
    if os.path.isdir(ddir):
        for f in sorted(os.listdir(ddir)):
            p = os.path.join(ddir, f)
            if os.path.isfile(p) and f.endswith((".jsonl", ".txt", ".json")):
                rel = "data/" + f
                data_files.append(rel)
                node(rel, "data")

    # platforms (from platforms.py)
    plats = []
    try:
        src = _read(os.path.join(ROOT, "scripts", "platforms.py"))
        m = re.search(r"PLATFORMS\s*=\s*\{(.*?)\n\}", src, re.S)
        if m:
            plats = re.findall(r'^\s{4}"([a-z0-9\-]+)":', m.group(1), re.M)
    except Exception:
        pass
    for p in plats:
        node("platform:" + p, "platform")

    # edges: script -> data (mention), script imports script, doc -> script, doc -> platform
    for rel in scripts:
        txt = _read(os.path.join(ROOT, rel))
        for d in data_files:
            if os.path.basename(d) in txt:
                edges.append({"from": rel, "to": d, "rel": "uses_data"})
        for other in scripts:
            if other == rel:
                continue
            base = os.path.splitext(os.path.basename(other))[0]
            if re.search(r"\b(import|from)\s+" + re.escape(base) + r"\b", txt):
                edges.append({"from": rel, "to": other, "rel": "imports"})
        try:
            tree = ast.parse(txt)
            for n in ast.walk(tree):
                if isinstance(n, (ast.Import, ast.ImportFrom)):
                    mod = getattr(n, "module", None) or ""
                    if mod in ("hindi_lang", "voice_text", "bhav_vistar", "platforms"):
                        edges.append({"from": rel, "to": "scripts/" + mod + ".py", "rel": "imports"})
        except SyntaxError:
            pass

    for rel in docs:
        txt = _read(os.path.join(ROOT, rel))
        for s in scripts:
            if os.path.basename(s) in txt:
                edges.append({"from": rel, "to": s, "rel": "mentions"})
        for p in plats:
            if p in txt.lower():
                edges.append({"from": rel, "to": "platform:" + p, "rel": "mentions"})

    # dedupe edges
    seen, out = set(), []
    for e in edges:
        k = (e["from"], e["to"], e["rel"])
        if k in seen:
            continue
        seen.add(k)
        out.append(e)
    return {"nodes": list(nodes.values()), "edges": out}


def impact(g, target):
    """Impact analysis: kaun is node par depend karta hai (reverse) + ye kis par."""
    rev = [e for e in g["edges"] if e["to"] == target]
    fwd = [e for e in g["edges"] if e["from"] == target]
    return rev, fwd


def _print_impact(g, target):
    rev, fwd = impact(g, target)
    print(f"target: {target}")
    print(f"  dependents (isko use karte hain): {len(rev)}")
    for e in rev[:20]:
        print(f"    <- {e['from']}  [{e['rel']}]")
    print(f"  depends on: {len(fwd)}")
    for e in fwd[:20]:
        print(f"    -> {e['to']}  [{e['rel']}]")
    if not rev:
        print("  koi dependent nahi (leaf node) — badlav ka risk kam")


def main() -> int:
    g = build()
    if "--top" in sys.argv:
        import collections
        rev = collections.Counter(e["to"] for e in g["edges"])
        for n, c in rev.most_common(15):
            print(f"{c:3}  {n}")
        return 0
    if "--impact" in sys.argv:
        t = sys.argv[sys.argv.index("--impact") + 1]
        _print_impact(g, t)
        return 0
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "knowledge-graph.json"), "w", encoding="utf-8") as f:
        json.dump(g, f, ensure_ascii=False, indent=1)
    if "--json" in sys.argv:
        print(json.dumps(g, ensure_ascii=False)[:2000])
        return 0
    from collections import Counter
    kc = Counter(n["kind"] for n in g["nodes"])
    ec = Counter(e["rel"] for e in g["edges"])
    print(f"nodes {len(g['nodes'])} | edges {len(g['edges'])}")
    print("node kinds:", dict(kc))
    print("edge kinds:", dict(ec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
