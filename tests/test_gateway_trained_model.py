"""tests/test_gateway_trained_model.py — trained Kaggle model LocalProvider se juda hai."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from model_gateway import LocalProvider  # noqa: E402


class TestTrainedModelConnected(unittest.TestCase):
    def test_default_ckpt_is_trained_model(self):
        p = LocalProvider()
        self.assertTrue(p.ckpt.endswith("kaggle-mid-model.pt"))
        self.assertTrue(p.available())

    def test_ckpt_has_model_config(self):
        import torch
        ck = torch.load(os.path.join(ROOT, "reports", "kaggle-mid-model.pt"),
                        map_location="cpu", weights_only=False)
        self.assertIn("model_config", ck)
        self.assertIn("model_state", ck)
        self.assertGreaterEqual(ck["step"], 20000)

    def test_env_override(self):
        os.environ["SEETAL_CKPT"] = "/nonexistent/x.pt"
        try:
            p = LocalProvider()
            self.assertTrue(p.ckpt.endswith("kaggle-mid-model.pt"))  # missing -> next
        finally:
            os.environ.pop("SEETAL_CKPT", None)


if __name__ == "__main__":
    unittest.main()


class TestStatusShowsModel(unittest.TestCase):
    def test_status_models_section(self):
        import status as S
        m = S.models_section()
        self.assertIn("text", m)
        self.assertTrue(m["local_provider"]["available"])
        self.assertEqual(m["local_provider"]["ckpt"], "kaggle-mid-model.pt")


class TestAuditFixes(unittest.TestCase):
    def test_agent_has_ask(self):
        s = open(os.path.join(ROOT, "agent.py"), encoding="utf-8").read()
        self.assertIn("def cmd_ask", s)
        self.assertIn('cmd == "ask"', s)

    def test_gateway_auto_device(self):
        s = open(os.path.join(ROOT, "model_gateway.py"), encoding="utf-8").read()
        self.assertIn("torch.cuda.is_available()", s)
        self.assertIn("_device", s)

    def test_verify_sh_pipefail(self):
        s = open(os.path.join(ROOT, "verify.sh"), encoding="utf-8").read()
        self.assertIn("set -o pipefail", s)


class TestAudit2Fixes(unittest.TestCase):
    def test_local_only_mode(self):
        import model_gateway as MG
        os.environ["SEETAL_LOCAL_ONLY"] = "1"
        try:
            ps = MG.default_providers()
            self.assertEqual([p.name for p in ps], ["local"])
        finally:
            os.environ.pop("SEETAL_LOCAL_ONLY", None)

    def test_agent_runtime_gateway_wired(self):
        import agent_runtime as A
        reg = A._demo_registry()
        self.assertIn("ask", reg)
        self.assertTrue(callable(A.gateway_plan))

    def test_serve_script_exists(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "serve.py")))


class TestSystemPrompt(unittest.TestCase):
    def test_prompt_v3_has_identity(self):
        p = os.path.join(ROOT, "prompts", "system.md")
        s = open(p, encoding="utf-8").read()
        self.assertIn("Tum SEETAL ho", s)
        self.assertIn("version: 3", s)
        self.assertIn("model_gateway", s)
        self.assertIn("verify nahi hua", s)
