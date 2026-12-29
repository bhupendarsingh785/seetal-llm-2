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
