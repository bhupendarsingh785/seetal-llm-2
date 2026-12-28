"""tests/test_kaggle_heal.py — kaggle_heal.should_heal ke rules."""
import unittest

from scripts.kaggle_heal import should_heal


class TestShouldHeal(unittest.TestCase):
    def test_error_heals(self):
        self.assertTrue(should_heal("ERROR", 0))

    def test_cancel_heals(self):
        self.assertTrue(should_heal("CANCEL", 1))

    def test_complete_no_heal(self):
        self.assertFalse(should_heal("COMPLETE", 0))

    def test_running_no_heal(self):
        self.assertFalse(should_heal("RUNNING", 0))

    def test_queued_no_heal(self):
        self.assertFalse(should_heal("QUEUED", 0))

    def test_limit_reached(self):
        self.assertFalse(should_heal("ERROR", 2))

    def test_lowercase_error_heals(self):
        self.assertTrue(should_heal("error", 0))

    def test_unknown_no_heal(self):
        self.assertFalse(should_heal("UNKNOWN", 0))


if __name__ == "__main__":
    unittest.main()
