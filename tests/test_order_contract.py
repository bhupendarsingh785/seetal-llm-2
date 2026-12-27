"""tests/test_order_contract.py — OrderContract + route_with_vigilance (unittest style)."""
import unittest

from order_contract import OrderContract, route_with_vigilance


def _c(**kw):
    base = dict(intent="train", domain="kaggle", targets=["seetal-gpu-v2"],
                confidence=0.9, risk_level="LOW", missing_info=[], raw_order="train karo")
    base.update(kw)
    return OrderContract(**base)


class TestOrderContract(unittest.TestCase):
    def test_missing_info_clarify(self):
        r = route_with_vigilance(_c(missing_info=["kaunsa dataset?"]))
        self.assertEqual(r["action"], "CLARIFY")
        self.assertEqual(r["questions"], ["kaunsa dataset?"])

    def test_low_confidence_clarify(self):
        r = route_with_vigilance(_c(confidence=0.5))
        self.assertEqual(r["action"], "CLARIFY")
        self.assertIn("confidence", r["reason"].lower())

    def test_nan_confidence_rejected_at_construction(self):
        with self.assertRaises(ValueError):
            _c(confidence=float("nan"))

    def test_confidence_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            _c(confidence=1.5)
        with self.assertRaises(ValueError):
            _c(confidence=-0.2)

    def test_risk_level_lowercase_is_normalised(self):
        self.assertEqual(route_with_vigilance(_c(risk_level="high"))["action"], "CONFIRM_REQUIRED")

    def test_risk_level_typo_rejected(self):
        with self.assertRaises(ValueError):
            _c(risk_level="HIHG")

    def test_empty_targets_clarify(self):
        self.assertEqual(route_with_vigilance(_c(targets=[]))["action"], "CLARIFY")

    def test_empty_intent_clarify(self):
        self.assertEqual(route_with_vigilance(_c(intent="  "))["action"], "CLARIFY")

    def test_high_risk_needs_confirm(self):
        r = route_with_vigilance(_c(risk_level="HIGH"))
        self.assertEqual(r["action"], "CONFIRM_REQUIRED")
        self.assertIn("rollback_ready", r["pre_checks"])

    def test_low_risk_executes(self):
        r = route_with_vigilance(_c(risk_level="LOW"))
        self.assertEqual(r["action"], "EXECUTE")
        self.assertTrue(r["verify_after"])

    def test_min_conf_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            route_with_vigilance(_c(), min_conf=2.0)
        with self.assertRaises(ValueError):
            route_with_vigilance(_c(), min_conf=float("nan"))

    def test_nan_never_executes_even_if_forced(self):
        c = _c()
        object.__setattr__(c, "confidence", float("nan"))
        self.assertEqual(route_with_vigilance(c)["action"], "CLARIFY")


if __name__ == "__main__":
    unittest.main()
