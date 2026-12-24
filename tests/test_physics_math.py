"""test_physics_math.py — physics-math dataset ke invariants (24 Dec 2026).

Arjun: "physics maths, jo hamare pass nahin hai sab kuchh lao deep learning
deep research karke, fir trening kro ... duplicate kabhi"
"""
import os
import unittest
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "hindi-physics-math.txt")


@unittest.skipUnless(os.path.exists(DATA), 'data/hindi-physics-math.txt repo me nahi (gitignored)')
class TestPhysicsMathData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = open(DATA, encoding="utf-8").read()
        cls.lines = [l.strip() for l in cls.text.splitlines() if l.strip()]
        cls.content = [l for l in cls.lines if "—" in l and not l.startswith("#")]
        cls.unique = list(dict.fromkeys(cls.content))
        cls.c = Counter(cls.lines)

    def test_enough_formulas(self):
        self.assertGreaterEqual(len(self.unique), 250)

    def test_all_equal_repeat(self):
        """Sab lines barabar repeat — koi section kamzor na rahe."""
        want = self.c[self.unique[0]]
        for l in self.unique:
            self.assertEqual(self.c[l], want, f"repeat galat: {l[:50]}")
        self.assertGreaterEqual(want, 150)

    def test_no_conflicting_heads(self):
        heads = {}
        for l in self.unique:
            head, _, tail = l.partition("—")
            head = head.strip()
            if head in heads and heads[head] != tail.strip():
                self.fail(f"conflict: {head!r}")
            heads[head] = tail.strip()

    def test_no_duplicate_names(self):
        """Ek hi naam do baar nahi (physics/math dono me)."""
        names = [l.split(":")[1].split("—")[0].strip() for l in self.unique]
        self.assertEqual(len(names), len(set(names)))

    def test_sections(self):
        self.assertIn("भौतिकी:", self.text)
        self.assertIn("गणित:", self.text)

    def test_new_formulas_present(self):
        """24 Dec 2026 ke naye 59 formula (28 physics + 31 maths) data me hain."""
        for name in ("bernoulli_pressure", "poiseuille_flow", "compton_shift",
                     "schwarzschild_radius", "transformer_secondary",
                     "transpose_2x2", "inverse_2x2", "eigenvalues_2x2",
                     "poisson_prob", "catalan", "mod_inverse"):
            self.assertIn(name, self.text, f"missing: {name}")

    def test_duplicate_removed_from_physics(self):
        """area_circle / volume_sphere ab sirf गणित me hain."""
        phys = [l for l in self.unique if l.startswith("भौतिकी:")]
        math = [l for l in self.unique if l.startswith("गणित:")]
        for name in ("area_circle", "volume_sphere"):
            self.assertFalse(any(f": {name} —" in l for l in phys), name)
            self.assertTrue(any(f": {name} —" in l for l in math), name)


if __name__ == "__main__":
    unittest.main()
