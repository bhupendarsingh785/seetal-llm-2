"""tests/test_ai_intel_impl.py — rag_onehop, block_diffusion, cheat_guard."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m(name):
    p = os.path.join(ROOT, "scripts", name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_rag_onehop_ask():
    r = _m("rag_onehop")
    out = r.ask("hook kaise banta hai", bank="_no_such_bank_xyz", k=2)
    assert out["hops"] == 1 and "answer" in out and isinstance(out["context"], list)
    assert "जवाब" in out["answer"]


def test_block_diffusion_blocks():
    b = _m("block_diffusion")
    res = b.draft_blocks("video hook", n_blocks=2)
    assert len(res["blocks"]) == 2
    assert all("score" in x and "ok" in x for x in res["blocks"])
    assert b.decode(res)


def test_cheat_guard_detect_and_report(tmp_path):
    c = _m("cheat_guard")
    subs = [{"agent": "a", "task": "t1", "answer": "42"},
            {"agent": "b", "task": "t1", "answer": "42"},
            {"agent": "c", "task": "t2", "answer": "ek lamba sahi jawab yahan hai"}]
    ch = c.detect(subs)
    assert any(x["why"] == "duplicate chhota answer" for x in ch)
    assert c.detect([{"agent": "x", "task": "t", "answer": ""}])[0]["why"] == "khali answer"


def test_rag_onehop_confidence_and_order():
    r = _m("rag_onehop")
    out = r.ask("hook kaise banta hai", bank="_nope_bank_xyz", k=2)
    assert "confidence" in out["answer"] and "source" in out["answer"]
    # best (sabse zyada overlap wala) pehle aata hai
    ctx = out["context"]
    if len(ctx) > 1:
        from importlib import import_module
        assert out["answer"].index(ctx[0]) < out["answer"].index(ctx[-1])


def test_cheat_guard_normalises_and_severity():
    c = _m("cheat_guard")
    subs = [{"agent": "a", "task": "t", "answer": "42"},
            {"agent": "b", "task": "t", "answer": "  42 "}]
    ch = c.detect(subs)
    assert ch and ch[0]["severity"] == "high"
    big = "ek lamba jawab jo bilkul same hai dono agents ke paas"
    ch2 = c.detect([{"agent": "a", "task": "t", "answer": big},
                    {"agent": "b", "task": "t", "answer": big}])
    assert ch2 and ch2[0]["severity"] == "medium"


def test_block_diffusion_validation_and_tries():
    b = _m("block_diffusion")
    import pytest
    with pytest.raises(ValueError):
        b.draft_blocks("x", n_blocks=0)
    with pytest.raises(ValueError):
        b.draft_blocks("x", retries=-1)
    res = b.draft_blocks("video hook", n_blocks=1)
    assert "tries" in res["blocks"][0]
