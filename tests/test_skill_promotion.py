"""tests/test_skill_promotion.py — SkillCandidate + evaluate_promotion (unittest)."""
import unittest

from skill_promotion import SkillCandidate, evaluate_promotion


def _c(**kw):
    base = dict(name="mcp-calling", source="manual-spec", domain="OPS", risk_level="LOW",
                eval_pass_rate=0.9, regression_delta=0.0, has_rollback=True,
                tests=["test_x"])
    base.update(kw)
    return SkillCandidate(**base)


class TestSkillPromotion(unittest.TestCase):
    def test_missing_rollback(self):
        r = evaluate_promotion(_c(has_rollback=False))
        self.assertEqual(r["status"], "QUARANTINE")
        self.assertIn("missing_rollback_plan", r["blockers"])

    def test_no_tests(self):
        r = evaluate_promotion(_c(tests=[]))
        self.assertIn("no_verification_tests", r["blockers"])

    def test_blank_test_string_does_not_count(self):
        """purane code me tests=[""] pass ho jata tha."""
        r = evaluate_promotion(_c(tests=["  "]))
        self.assertEqual(r["status"], "QUARANTINE")

    def test_regression_blocks(self):
        r = evaluate_promotion(_c(regression_delta=-0.05))
        self.assertIn("regression_exceeds_threshold", r["blockers"])

    def test_nan_regression_delta_rejected(self):
        with self.assertRaises(ValueError):
            _c(regression_delta=float("nan"))

    def test_high_risk_low_eval_blocks(self):
        r = evaluate_promotion(_c(risk_level="HIGH", eval_pass_rate=0.90))
        self.assertEqual(r["status"], "QUARANTINE")
        self.assertIn("high_risk_requires_human_and_high_eval", r["blockers"])

    def test_high_risk_good_eval_ready_with_signoff(self):
        r = evaluate_promotion(_c(risk_level="HIGH", eval_pass_rate=0.97))
        self.assertEqual(r["status"], "READY_FOR_CANARY")
        self.assertTrue(r["requires_human_signoff"])

    def test_lowercase_high_is_normalised(self):
        r = evaluate_promotion(_c(risk_level="high", eval_pass_rate=0.90))
        self.assertEqual(r["status"], "QUARANTINE")

    def test_risk_typo_rejected(self):
        with self.assertRaises(ValueError):
            _c(risk_level="HIHG")

    def test_nan_eval_rate_rejected(self):
        with self.assertRaises(ValueError):
            _c(eval_pass_rate=float("nan"))

    def test_eval_rate_range(self):
        with self.assertRaises(ValueError):
            _c(eval_pass_rate=1.5)

    def test_low_eval_blocked_for_low_risk_too(self):
        """purane code me LOW risk + 0.0 eval -> READY_FOR_CANARY ho jata tha."""
        r = evaluate_promotion(_c(risk_level="LOW", eval_pass_rate=0.5))
        self.assertEqual(r["status"], "QUARANTINE")
        self.assertIn("eval_pass_rate_below_minimum", r["blockers"])

    def test_low_risk_ok_ready(self):
        r = evaluate_promotion(_c(risk_level="LOW", eval_pass_rate=0.85))
        self.assertEqual(r["status"], "READY_FOR_CANARY")
        self.assertFalse(r["requires_human_signoff"])

    def test_domain_validated(self):
        with self.assertRaises(ValueError):
            _c(domain="RANDOM")

    def test_empty_name_blocks(self):
        r = evaluate_promotion(_c(name="  "))
        self.assertIn("missing_name", r["blockers"])


if __name__ == "__main__":
    unittest.main()
