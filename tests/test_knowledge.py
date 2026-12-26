"""knowledge.py — hybrid retrieval (BM25 + trigram)."""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import knowledge as kn  # noqa: E402


DOCS = [
    {"source": "a.md", "text": "checkpoint save rng state atomic replace resume training"},
    {"source": "b.md", "text": "backend url shortener rate limiter job queue sqlite"},
    {"source": "c.md", "text": "smartness calibration brier score ece reliability"},
]


class TestKnowledge(unittest.TestCase):
    def test_tokenize(self):
        toks = kn.tokenize("Hello, दुनिया! 123")
        self.assertIn("hello", toks)
        self.assertIn("दुनिया", toks)

    def test_search_relevance(self):
        idx = kn.KnowledgeIndex(DOCS)
        res = idx.search("rng checkpoint", k=2)
        self.assertTrue(res)
        self.assertEqual(res[0]["source"], "a.md")

    def test_search_other(self):
        idx = kn.KnowledgeIndex(DOCS)
        res = idx.search("brier calibration")
        self.assertEqual(res[0]["source"], "c.md")

    def test_empty_index(self):
        self.assertEqual(kn.KnowledgeIndex([]).search("kuch bhi"), [])

    def test_save_load_roundtrip(self):
        idx = kn.KnowledgeIndex(DOCS)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "idx.json")
            idx.save(p)
            idx2 = kn.KnowledgeIndex.load(p)
            self.assertEqual(len(idx2.docs), 3)
            self.assertEqual(idx2.search("rate limiter")[0]["source"], "b.md")


if __name__ == "__main__":
    unittest.main()
