"""tests/test_self_distill.py — self-distilling loop (Dory2.0-style)."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "scripts", "self_distill.py")


def _m():
    spec = importlib.util.spec_from_file_location("self_distill", S)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_verify_scores():
    m = _m()
    assert m.verify("q?", "") == 0.0
    good = "यह जवाब है — pehle कारण, फिर असर, फिर अगला कदम।"
    assert m.verify("q?", good) >= 0.6
    assert m.verify("same", "same") < m.verify("q?", good)


def test_best_of_picks_highest():
    m = _m()
    b, sc = m.best_of("hook kaise?", ["", "छोटा", "hook kaise? — iska jawab: pehle karan, phir asar."])
    assert sc >= 0.6 and "karan" in b


def test_run_and_save(tmp_path):
    m = _m()
    rows = m.run(3)
    assert len(rows) == 3
    assert all("score" in r and "kept" in r for r in rows)
    assert any(r["kept"] for r in rows)


def test_prompts_file_exists():
    assert os.path.exists(os.path.join(ROOT, "data", "self-distill-prompts.txt"))


def test_verify_penalises_prompt_repeat():
    m = _m()
    p = "video ka hook kaise banta hai?"
    assert m.verify(p, p) < 0.6                       # sirf prompt repeat -> reject
    good = "hook pehle do second me aata hai — pehle karan, phir asar."
    assert m.verify(p, good) >= 0.6


def test_evidence_polarity():
    m = _m()
    rows = m.run(2)
    assert all(r.get("evidence") in ("success", "failure") for r in rows)
    assert all((r["evidence"] == "success") == r["kept"] for r in rows)
