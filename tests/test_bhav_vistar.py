"""bhav-vistar (up-bhav) dataset + sentences test."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "data", "hindi-bhav-vistar.jsonl")
S = os.path.join(ROOT, "data", "vaani-vistar-sentences.jsonl")


def load(p=P):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def test_vistar_shape():
    rows = load()
    assert len(rows) >= 30
    bhavs = {r["bhav"] for r in rows}
    assert len(bhavs) >= 8
    for r in rows:
        assert r["upbhav"]
        assert len(r["words"]) >= 4
        assert len(r["phrases"]) >= 2
        assert 0 <= r["intensity"] <= 1
        assert r["bhav_hi"]


def test_krodh_subtypes():
    rows = [r for r in load() if r["bhav"] == "krodh"]
    names = {r["upbhav"] for r in rows}
    assert len(rows) >= 4
    assert "चिढ़" in names and "जलन" in names


def test_vistar_sentences():
    rows = load(S)
    assert len(rows) >= 100
    assert len({r["text"] for r in rows}) == len(rows)
    for r in rows:
        assert r["text"][-1] in "।!"
        assert r["upbhav"] and r["bhav"]
