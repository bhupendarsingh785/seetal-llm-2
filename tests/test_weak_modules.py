"""tests/test_weak_modules.py — kam test wale modules ko majbut karna.

contracts · order_contract · plugin_registry · skill_promotion · multimodal
"""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


class TestContracts(unittest.TestCase):
    def test_requires_pass(self):
        from contracts import requires

        @requires(lambda x: x >= 0, "x >= 0")
        def f(x):
            return x * 2
        self.assertEqual(f(3), 6)

    def test_requires_fail(self):
        from contracts import requires, ContractError

        @requires(lambda x: x >= 0, "x >= 0")
        def f(x):
            return x
        with self.assertRaises(ContractError):
            f(-1)

    def test_ensures_fail(self):
        from contracts import ensures, ContractError

        @ensures(lambda r, x: r >= 0, "result >= 0")
        def f(x):
            return x
        with self.assertRaises(ContractError):
            f(-5)


class TestOrderContract(unittest.TestCase):
    def _c(self, **kw):
        from order_contract import OrderContract
        d = dict(intent="bhejo", domain="chat", targets=["x"], confidence=0.9,
                 risk_level="LOW", missing_info=[], raw_order="x bhejo")
        d.update(kw)
        return OrderContract(**d)

    def test_risk_typo_rejected(self):
        with self.assertRaises(ValueError):
            self._c(risk_level="HIGHH")

    def test_confidence_nan_rejected(self):
        with self.assertRaises(ValueError):
            self._c(confidence=float("nan"))

    def test_confidence_out_of_range(self):
        with self.assertRaises(ValueError):
            self._c(confidence=1.5)

    def test_low_conf_clarify(self):
        from order_contract import route_with_vigilance
        r = route_with_vigilance(self._c(confidence=0.3))
        self.assertEqual(r["action"], "CLARIFY")

    def test_high_risk_needs_confirm(self):
        from order_contract import route_with_vigilance
        r = route_with_vigilance(self._c(risk_level="HIGH", confidence=0.95))
        self.assertEqual(r["action"], "CONFIRM_REQUIRED")

    def test_empty_intent_clarify(self):
        from order_contract import route_with_vigilance
        r = route_with_vigilance(self._c(intent=""))
        self.assertEqual(r["action"], "CLARIFY")


class TestPluginRegistry(unittest.TestCase):
    def test_register_call_unregister(self):
        from plugin_registry import Registry, Plugin
        r = Registry()
        r.register(Plugin(name="add", fn=lambda a, b: a + b))
        self.assertEqual(r.call("add", a=1, b=2), 3)
        self.assertTrue(r.unregister("add"))
        self.assertFalse(r.unregister("add"))

    def test_duplicate_raises(self):
        from plugin_registry import Registry, Plugin, PluginError
        r = Registry()
        r.register(Plugin(name="x", fn=lambda: 1))
        with self.assertRaises(PluginError):
            r.register(Plugin(name="x", fn=lambda: 2))

    def test_disabled_raises(self):
        from plugin_registry import Registry, Plugin, PluginError
        r = Registry()
        r.register(Plugin(name="x", fn=lambda: 1))
        r.enable("x", False)
        with self.assertRaises(PluginError):
            r.call("x")

    def test_non_callable_rejected(self):
        from plugin_registry import Registry, Plugin, PluginError
        r = Registry()
        with self.assertRaises(PluginError):
            r.register(Plugin(name="x", fn="not callable"))

    def test_hooks_and_save(self):
        from plugin_registry import Registry, Plugin
        r = Registry()
        r.register(Plugin(name="x", fn=lambda: 1))
        got = []
        r.on("ev", lambda p: got.append(p))
        r.emit("ev", 5)
        self.assertEqual(got, [5])
        p = os.path.join(tempfile.mkdtemp(), "reg.json")
        r.save(p)
        self.assertTrue(os.path.exists(p))


class TestSkillPromotion(unittest.TestCase):
    def _c(self, **kw):
        from skill_promotion import SkillCandidate
        d = dict(name="x", source="manual", domain="OPS", risk_level="LOW",
                 eval_pass_rate=0.96, regression_delta=0.0, has_rollback=True, tests=["t"])
        d.update(kw)
        return SkillCandidate(**d)

    def test_ready(self):
        from skill_promotion import evaluate_promotion
        self.assertEqual(evaluate_promotion(self._c())["status"], "READY_FOR_CANARY")

    def test_no_rollback_quarantine(self):
        from skill_promotion import evaluate_promotion
        r = evaluate_promotion(self._c(has_rollback=False))
        self.assertEqual(r["status"], "QUARANTINE")
        self.assertIn("missing_rollback_plan", r["blockers"])

    def test_no_tests_quarantine(self):
        from skill_promotion import evaluate_promotion
        r = evaluate_promotion(self._c(tests=[]))
        self.assertEqual(r["status"], "QUARANTINE")

    def test_regression_blocker(self):
        from skill_promotion import evaluate_promotion
        r = evaluate_promotion(self._c(regression_delta=-0.2))
        self.assertIn("regression_exceeds_threshold", r["blockers"])

    def test_high_risk_low_eval(self):
        from skill_promotion import evaluate_promotion
        r = evaluate_promotion(self._c(risk_level="HIGH", eval_pass_rate=0.9))
        self.assertEqual(r["status"], "QUARANTINE")

    def test_bad_risk_rejected(self):
        with self.assertRaises(ValueError):
            self._c(risk_level="NOPE")


class TestMultimodal(unittest.TestCase):
    def test_image_stats(self):
        try:
            from PIL import Image
        except Exception:
            self.skipTest("PIL nahi hai (CI)")
        import multimodal
        p = os.path.join(tempfile.mkdtemp(), "t.png")
        Image.new("RGB", (20, 10), (255, 0, 0)).save(p)
        s = multimodal.image_stats(p)
        self.assertEqual((s["width"], s["height"]), (20, 10))
        self.assertEqual(s["mean_rgb"], [255, 0, 0])

    def test_video_probe(self):
        import multimodal
        v = "/scratch/input/super_power.mp4"
        if not os.path.exists(v):
            self.skipTest("video nahi hai")
        info = multimodal.video_probe(v)
        self.assertGreater(info["duration_s"], 0)
        self.assertGreater(info["width"], 0)
