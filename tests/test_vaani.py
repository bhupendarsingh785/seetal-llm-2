"""vaani-sentences.jsonl test."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "data", "vaani-sentences.jsonl")
DEV = set("अआइईउऊऋएऐओऔअंअःकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह")


def load():
    rows = []
    with open(P, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def test_counts():
    rows = load()
    assert len(rows) == 400, len(rows)
    emo = {}
    for r in rows:
        emo[r["emotion"]] = emo.get(r["emotion"], 0) + 1
    assert len(emo) == 10
    assert all(v == 40 for v in emo.values()), emo


def test_fields_and_unique():
    rows = load()
    texts = [r["text"] for r in rows]
    assert len(set(texts)) == len(texts)
    for r in rows:
        assert r["text"].strip()
        assert r["lang"] == "hi"
        assert any(ch in DEV for ch in r["text"])
        assert r["text"][-1] in "।!", r["text"]
