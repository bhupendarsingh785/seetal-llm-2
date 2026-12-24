"""test_behaviour.py — behaviour dataset ke invariants kabhi na toote (24 Dec 2026).

Arjun: "full humne behaviour ki trening karwao deep research deep analys deep
learning ke sath, kuch bhi nahin rahena chahiye"
"""
import os
import sys
import unittest
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_behaviour as bb  # noqa: E402
import os as _os
_DATA = _os.path.join(ROOT, 'data', 'hindi-behaviour.txt')


@unittest.skipUnless(_os.path.exists(_DATA), 'data/hindi-behaviour.txt repo me nahi (gitignored)')
class TestBehaviourData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = bb.build_text()
        cls.lines = [l.strip() for l in cls.text.splitlines() if l.strip()]
        cls.content = [l for l in cls.lines if "—" in l and not l.startswith("#")]
        cls.unique = list(dict.fromkeys(cls.content))
        cls.c = Counter(cls.lines)

    def test_abhyas_at_least_150(self):
        self.assertGreaterEqual(bb.ABHYAS_REPEAT, 150)

    def test_all_content_repeat_equal(self):
        """Sab content lines barabar repeat — koi section kamzor na rahe."""
        want = bb.ABHYAS_REPEAT + 1   # body 1 + abhyas 150
        for l in self.unique:
            self.assertEqual(self.c[l], want, f"repeat galat: {l[:50]}")

    def test_enough_content(self):
        self.assertGreaterEqual(len(self.unique), 60)

    def test_no_conflicting_heads(self):
        """Ek hi head ka do alag jawab nahi hona chahiye."""
        heads = {}
        for l in self.unique:
            head, _, tail = l.partition("—")
            head = head.strip()
            if head in heads and heads[head] != tail.strip():
                self.fail(f"conflict: {head!r}")
            heads[head] = tail.strip()

    def test_sections_present(self):
        for sec in ("दूरी", "बातचीत की बारी", "बैकचैनल", "सिर हिलाना",
                    "आँख", "पलक", "सिर", "चलना", "हाथ के इशारे",
                    "भाव", "शिष्टाचार", "स्थिति और व्यवहार"):
            self.assertIn(sec, self.text, f"section missing: {sec}")

    def test_numbers_from_research(self):
        for fact in ("200 मिलीसेकंड", "33.7", "6.9 बार", "1.37 मीटर",
                     "17 बार", "75.7", "0.71 मीटर", "113 कदम"):
            self.assertIn(fact, self.text, f"fact missing: {fact}")


if __name__ == "__main__":
    unittest.main()
