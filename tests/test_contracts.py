"""contracts.py — requires / ensures (Rattle ka idea)."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from contracts import ContractError, ensures, requires  # noqa: E402


class TestContracts(unittest.TestCase):
    def test_requires_pass(self):
        @requires(lambda x: x >= 0, "x >= 0")
        def f(x):
            return x + 1
        self.assertEqual(f(1), 2)

    def test_requires_fail(self):
        @requires(lambda x: x >= 0, "x >= 0")
        def f(x):
            return x + 1
        with self.assertRaises(ContractError):
            f(-1)

    def test_ensures(self):
        @ensures(lambda r, x: r >= 0, "result >= 0")
        def f(x):
            return abs(x)
        self.assertEqual(f(-3), 3)

    def test_ensures_fail(self):
        @ensures(lambda r, x: r > 0, "result > 0")
        def f(x):
            return 0
        with self.assertRaises(ContractError):
            f(1)

    def test_stack(self):
        @requires(lambda x: x > 0, "x > 0")
        @ensures(lambda r, x: r > x, "r > x")
        def inc(x):
            return x + 1
        self.assertEqual(inc(5), 6)


if __name__ == "__main__":
    unittest.main()
