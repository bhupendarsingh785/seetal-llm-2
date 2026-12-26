"""model_gateway.py — routing, circuit breaker, retry, adapters."""
import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import model_gateway as mg  # noqa: E402


class FakeProvider(mg.Provider):
    def __init__(self, name, ok=True, caps=("chat",), available=True):
        self.name = name
        self.capabilities = tuple(caps)
        self._ok = ok
        self._available = available
        self.calls = 0

    def available(self):
        return self._available

    def complete(self, prompt, **kw):
        self.calls += 1
        if not self._ok:
            raise mg.ProviderError("boom")
        return {"text": f"{self.name}: {prompt}", "usage": {}}


class TestGateway(unittest.TestCase):
    def test_local_first(self):
        loc = FakeProvider("local", caps=("chat", "local"))
        ext = FakeProvider("openai")
        gw = mg.ModelGateway(providers=[loc, ext], order=["local", "openai"])
        out = gw.complete("hi")
        self.assertEqual(out["provider"], "local")
        self.assertEqual(ext.calls, 0)

    def test_fallback_when_unavailable(self):
        loc = FakeProvider("local", available=False)
        ext = FakeProvider("openai")
        gw = mg.ModelGateway(providers=[loc, ext], order=["local", "openai"])
        out = gw.complete("hi")
        self.assertEqual(out["provider"], "openai")

    def test_capability_filter(self):
        a = FakeProvider("local", caps=("chat",))
        b = FakeProvider("vision", caps=("vision",))
        gw = mg.ModelGateway(providers=[a, b], order=["local", "vision"])
        out = gw.complete("pic", capability="vision")
        self.assertEqual(out["provider"], "vision")

    def test_circuit_breaker_opens(self):
        bad = FakeProvider("bad", ok=False)
        good = FakeProvider("good")
        br = mg.CircuitBreaker(fail_threshold=2, reset_after=60)
        gw = mg.ModelGateway(providers=[bad, good], order=["bad", "good"],
                             breaker=br, retries=0)
        gw.complete("x")
        gw.complete("x")
        self.assertFalse(br.allow("bad"))
        before = bad.calls
        gw.complete("x")
        self.assertEqual(bad.calls, before)     # breaker khula -> skip
        self.assertEqual(gw.calls[-1]["provider"], "good")

    def test_retry_then_success(self):
        class Flaky(mg.Provider):
            name = "flaky"
            capabilities = ("chat",)

            def __init__(self):
                self.n = 0

            def complete(self, prompt, **kw):
                self.n += 1
                if self.n == 1:
                    raise mg.ProviderError("first fail")
                return {"text": "ok", "usage": {}}

        f = Flaky()
        gw = mg.ModelGateway(providers=[f], order=["flaky"], retries=1)
        out = gw.complete("x")
        self.assertEqual(out["attempts"], 2)
        self.assertEqual(out["text"], "ok")

    def test_all_fail_raises(self):
        bad = FakeProvider("bad", ok=False)
        gw = mg.ModelGateway(providers=[bad], order=["bad"], retries=0)
        with self.assertRaises(mg.ProviderError):
            gw.complete("x")


class _Capture(BaseHTTPRequestHandler):
    body = None

    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        _Capture.body = json.loads(self.rfile.read(n).decode())
        _Capture.headers = {k.lower(): v for k, v in self.headers.items()}
        if "anthropic" in _Capture.body.get("model", ""):
            out = {"content": [{"type": "text", "text": "hello"}]}
        else:
            out = {"choices": [{"message": {"content": "hello"}}], "usage": {"total_tokens": 5}}
        b = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


class TestAdapters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), _Capture)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_openai_compat_payload(self):
        os.environ["TEST_KEY_OPENAI"] = "sk-test"
        p = mg.OpenAICompatProvider("openai", f"http://127.0.0.1:{self.port}/v1/chat/completions",
                                    "TEST_KEY_OPENAI", "my-model")
        self.assertTrue(p.available())
        out = p.complete("hi", max_tokens=5)
        self.assertEqual(out["text"], "hello")
        self.assertEqual(_Capture.body["model"], "my-model")
        self.assertEqual(_Capture.body["messages"][0]["content"], "hi")
        self.assertIn("Bearer sk-test", _Capture.headers.get("authorization", ""))

    def test_anthropic_payload(self):
        os.environ["TEST_KEY_ANTHROPIC"] = "sk-ant"
        p = mg.AnthropicProvider(key_env="TEST_KEY_ANTHROPIC", model="anthropic-model")
        p.url = f"http://127.0.0.1:{self.port}/v1/messages"
        out = p.complete("hi")
        self.assertEqual(out["text"], "hello")
        self.assertEqual(_Capture.body["messages"][0]["content"], "hi")
        self.assertEqual(_Capture.headers.get("x-api-key"), "sk-ant")


if __name__ == "__main__":
    unittest.main()
