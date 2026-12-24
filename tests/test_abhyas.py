"""test_abhyas.py — abhyas (dohrana) ka invariant kabhi na toote.

Arjun: "abhyas ko kam se kam 150 guna bada karna chahie" +
       "test karke verify karo... taki yah kamjor na pade kabhi"
"""
import os
import sys
import unittest
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_bhavna as bb  # noqa: E402


class TestAbhyas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = bb.build_text()
        cls.lines = [l.strip() for l in cls.text.splitlines() if l.strip()]
        cls.c = Counter(cls.lines)
        cls.ab = sorted(l for l in cls.c if cls.c[l] > 1)

    def test_repeat_at_least_150(self):
        self.assertGreaterEqual(bb.ABHYAS_REPEAT, 150)

    def test_abhyas_lines_exist(self):
        self.assertTrue(self.ab, "koi abhyas line nahi")

    def test_abhyas_count_exact(self):
        want = bb.ABHYAS_REPEAT + bb.BASE_REPEAT + 1
        hard = [l for l in self.c if self.c[l] >= want]
        self.assertTrue(hard)
        for l in hard:
            self.assertEqual(self.c[l], want, f"abhyas count galat: {l[:40]}")

    def test_baseline_repeat(self):
        """Baaki content lines ka baseline repeat (mixture) — 10x."""
        want = bb.BASE_REPEAT + 1
        others = [l for l in self.c if self.c[l] not in (1, want, )]
        bad = [l for l in others if self.c[l] < bb.ABHYAS_REPEAT]
        self.assertEqual(bad, [], f"count galat: {bad[:2]}")

    def test_abhyas_explained(self):
        self.assertIn("अभ्यास क्या है", self.text)

    def test_heads_unique(self):
        """Har content line ka prompt (— se pehle) alag ho — warna confuse."""
        heads = []
        for l in dict.fromkeys(l for l in self.lines
                               if "—" in l and not l.startswith("#")):
            mk = "मतलब:" if "मतलब:" in l else "—"
            heads.append(l.partition(mk)[0])
        dup = [h for h, n in Counter(heads).items() if n > 1]
        self.assertEqual(dup, [], f"duplicate head: {dup[:3]}")

    def test_eval_marker_present(self):
        covered = [l for l in self.c if "मतलब:" in l]
        self.assertGreater(len(covered), 50)


if __name__ == "__main__":
    unittest.main()
