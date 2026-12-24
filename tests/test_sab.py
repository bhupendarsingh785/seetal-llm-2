"""test_sab.py — sab skill datasets ek saath (data/hindi-sab.txt) — 24 Dec 2026.

Arjun: "Jo ek AI ko data chahiye vah data sabko le kar acche se train karo
ise, bekar ki chijon ko mat karna"
"""
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAB = os.path.join(ROOT, "data", "hindi-sab.txt")
PARTS = ["hindi-varnmala.txt", "hindi-bhavna.txt", "hindi-behaviour.txt",
         "hindi-physics-math.txt"]


@unittest.skipUnless(os.path.exists(SAB), 'data/hindi-sab.txt repo me nahi (gitignored)')
class TestSabData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = open(SAB, encoding="utf-8").read()
        cls.parts = {p: open(os.path.join(ROOT, "data", p), encoding="utf-8").read()
                     for p in PARTS}

    def test_all_parts_present(self):
        for p in PARTS:
            self.assertIn(self.parts[p].strip()[:200], self.text, f"part missing: {p}")

    def test_size_is_sum(self):
        total = sum(len(t) for t in self.parts.values())
        self.assertGreaterEqual(len(self.text), total)

    def test_sample_lines_each(self):
        for p in PARTS:
            lines = [l.strip() for l in self.parts[p].splitlines()
                     if l.strip() and not l.startswith("#") and "—" in l]
            self.assertTrue(lines, p)
            self.assertIn(lines[0], self.text, f"line missing from {p}")

    def test_four_headers(self):
        for h in ("हिंदी वर्णमाला", "भावनाएँ और षड्रिपु", "व्यवहार", "भौतिकी और गणित"):
            self.assertIn(h, self.text)

    def test_content_line_count(self):
        """SAB content lines = charo datasets ke content lines ka jod."""
        n_sab = len([l for l in self.text.splitlines() if l.strip() and not l.startswith("#") and "—" in l])
        n_parts = 0
        for p in PARTS:
            n_parts += len([l for l in self.parts[p].splitlines()
                            if l.strip() and not l.startswith("#") and "—" in l])
        self.assertEqual(n_sab, n_parts)


if __name__ == "__main__":
    unittest.main()
