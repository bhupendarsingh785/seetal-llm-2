"""tests/test_memory_mcp.py — memory MCP-style endpoint."""
import importlib.util
import json
import os
import threading
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "scripts", "memory_mcp.py")


def _m():
    spec = importlib.util.spec_from_file_location("memory_mcp", S)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_add_search_brief():
    m = _m()
    bank = "_test_bank"
    p = m.bank_path(bank)
    if os.path.exists(p):
        os.remove(p)
    m.add(bank, "attention me GQA KV cache chhota karta hai")
    r = m.search(bank, "GQA attention")
    assert r and "GQA" in r[0]["text"]
    assert m.brief(bank)["rows"] == 1
    os.remove(p)


def test_http_endpoints():
    m = _m()
    srv = m.make_server(0)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
    try:
        bank = "_http_bank"
        p = m.bank_path(bank)
        if os.path.exists(p):
            os.remove(p)
        req = urllib.request.Request(f"http://127.0.0.1:{port}/mcp/{bank}/add",
                                     data=json.dumps({"text": "video hook aur physics"}).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            assert r.status == 200
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/mcp/{bank}/search?q=physics", timeout=5) as r:
            d = json.loads(r.read())
            assert d["results"]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/mcp/{bank}/brief", timeout=5) as r:
            assert json.loads(r.read())["rows"] == 1
        os.remove(p)
    finally:
        srv.shutdown(); srv.server_close()


def test_consolidate_merges_near_duplicates():
    m = _m()
    bank = "_cons_bank"
    p = m.bank_path(bank)
    if os.path.exists(p):
        os.remove(p)
    m.add(bank, "video ka hook pehle do second me aata hai")
    m.add(bank, "video ka hook pehle do second me aata hai")
    m.add(bank, "physics me distance aur disha dono maap sakte hain")
    r = m.consolidate(bank)
    assert r["before"] == 3 and r["after"] == 2 and r["merged"] == 1
    os.remove(p)


def test_tools_list_and_call():
    m = _m()
    srv = m.make_server(0); port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
    try:
        def post(obj):
            req = urllib.request.Request(f"http://127.0.0.1:{port}/mcp/tools",
                                         data=json.dumps(obj).encode(),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=5) as r:
                return json.loads(r.read())
        tl = post({"method": "tools/list"})
        assert {x["name"] for x in tl["tools"]} >= {"search", "add", "brief", "consolidate"}
        bank = "_tools_bank"
        p = m.bank_path(bank)
        if os.path.exists(p):
            os.remove(p)
        post({"method": "tools/call", "params": {"name": "add", "arguments": {"bank": bank, "text": "video hook kaise banta hai"}}})
        res = post({"method": "tools/call", "params": {"name": "search", "arguments": {"bank": bank, "q": "hook"}}})
        assert res["result"]
        os.remove(p)
    finally:
        srv.shutdown(); srv.server_close()


def test_resources_and_prompts():
    m = _m()
    srv = m.make_server(0); port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
    try:
        def post(obj):
            req = urllib.request.Request(f"http://127.0.0.1:{port}/mcp/tools",
                                         data=json.dumps(obj).encode(),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=5) as r:
                return json.loads(r.read())
        rl = post({"method": "resources/list"})
        assert {x["uri"] for x in rl["resources"]} >= {"seetal://tasks", "seetal://memory-bank"}
        rd = post({"method": "resources/read", "params": {"uri": "seetal://tasks"}})
        assert "contents" in rd and rd["contents"][0]["text"]
        pr = post({"method": "prompts/get", "params": {"name": "recall"}})
        assert "prompt" in pr
    finally:
        srv.shutdown(); srv.server_close()
