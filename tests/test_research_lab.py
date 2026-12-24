"""test_research_lab.py — research/lab.py ka test (bina network)."""
import importlib.util
import os
import tempfile
import unittest

_LAB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "research", "lab.py")


def load_lab():
    spec = importlib.util.spec_from_file_location("research_lab", _LAB)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestLab(unittest.TestCase):
    def setUp(self):
        self.lab = load_lab()

    def test_slug(self):
        self.assertEqual(self.lab._slug("Hello World!"), "hello-world")
        self.assertEqual(self.lab._slug("  "), "note")

    def test_check_doc_ok_and_fail(self):
        with tempfile.TemporaryDirectory() as d:
            good = os.path.join(d, "GOOD.md")
            open(good, "w", encoding="utf-8").write(
                "# Topic\n\n2026-12-24\n\n## Sources\n- x\n\n## Humare liye matlab\n"
                + "text " * 200)
            self.assertEqual(self.lab.check_doc(good), [])
            bad = os.path.join(d, "BAD.md")
            open(bad, "w", encoding="utf-8").write("kuch bhi")
            self.assertTrue(self.lab.check_doc(bad))

    def test_queue_rows(self):
        with tempfile.TemporaryDirectory() as d:
            q = os.path.join(d, "QUEUE.md")
            open(q, "w", encoding="utf-8").write(
                "# Q\n\n- [x] done one\n- [ ] open two\n")
            old = self.lab.QUEUE
            self.lab.QUEUE = q
            try:
                rows = self.lab.queue_rows()
            finally:
                self.lab.QUEUE = old
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[0]["done"])
        self.assertFalse(rows[1]["done"])

    def test_all_real_docs_pass(self):
        bad = []
        for f in sorted(os.listdir(self.lab.LAB)):
            if f.endswith(".md"):
                p = os.path.join(self.lab.LAB, f)
                if self.lab.check_doc(p):
                    bad.append(f)
        self.assertEqual(bad, [], f"docs fail: {bad}")


if __name__ == "__main__":
    unittest.main()
