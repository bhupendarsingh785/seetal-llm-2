"""tests/test_remaining_intel.py — contradiction, loops2 config, a2a, bench."""
import importlib.util
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m(name):
    p = os.path.join(ROOT, "scripts", name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_memory_contradict_keeps_newest():
    m = _m("memory_mcp")
    bank = "_contra_bank"
    p = m.bank_path(bank)
    if os.path.exists(p):
        os.remove(p)
    m.add(bank, "hook pehle 2 second me aata hai")
    m.add(bank, "hook pehle 5 second me aata hai")
    r = m.contradict(bank)
    assert r["resolved"] == 1 and r["rows_after"] == 1
    assert "5" in m.load(bank)[0]["text"]
    os.remove(p)


def test_loops2_config_and_model():
    cfgp = os.path.join(ROOT, "configs", "loops2.json")
    d = json.load(open(cfgp, encoding="utf-8"))
    assert d["model"]["loops"] == 2
    try:
        import torch
        from seetal_llm_2.model import ModelConfig, SEETAL2
    except Exception:
        return                      # torch nahi hai to skip
    mc = ModelConfig(**d["model"])
    m1 = SEETAL2(ModelConfig(**{**d["model"], "loops": 1}))
    m2 = SEETAL2(mc)
    assert m1.n_params() == m2.n_params()          # loops = shared weights
    ids = torch.randint(0, 50, (1, 8))
    out = m2(ids)
    assert out.shape[:2] == (1, 8)


def test_a2a_register_send_inbox():
    a = _m("a2a")
    import tempfile
    d = tempfile.mkdtemp()
    a.D = d; a.AGENTS = os.path.join(d, "agents.jsonl"); a.MSGS = os.path.join(d, "messages.jsonl")
    a.register("agent_a", "video script")
    a.send("agent_a", "agent_b", "hook likho")
    ib = a.inbox("agent_b")
    assert ib and ib[0]["text"] == "hook likho"
    assert any(x["agent"] == "agent_a" for x in a.agents())


def test_bench_score_and_run():
    b = _m("bench_suite")
    assert b.score("hook pehle 2 second me aata hai", ["hook", "second"]) == 1.0
    out = b.run(lambda q: "hook second", rows=[{"q": "x", "expect_keywords": ["hook", "second"]}])
    assert out["avg"] == 1.0 and out["n"] == 1
