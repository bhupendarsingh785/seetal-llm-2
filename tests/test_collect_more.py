"""collect_more.py — quality filter (bekar data nahi)."""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(rel):
    spec = importlib.util.spec_from_file_location("cm", os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestCollectMore(unittest.TestCase):
    def setUp(self):
        self.cm = _load("scripts/collect_more.py")

    def test_good_en(self):
        good = ("Photosynthesis is the process by which green plants use sunlight "
                "to make food from carbon dioxide and water. It happens in the leaves "
                "and gives off oxygen as a result. ") * 2
        self.assertTrue(self.cm.good_en(good))

    def test_short_rejected(self):
        self.assertFalse(self.cm.good_en("short text"))

    def test_disambiguation_rejected(self):
        t = ("This page may refer to several things with the same name. " * 10)
        self.assertFalse(self.cm.good_en(t))

    def test_digit_heavy_rejected(self):
        t = "12345 67890 " * 30
        self.assertFalse(self.cm.good_en(t))

    def test_sources_have_files(self):
        for name, (fname, _gen) in self.cm.SOURCES.items():
            self.assertTrue(fname.endswith(".txt"), name)


if __name__ == "__main__":
    unittest.main()
