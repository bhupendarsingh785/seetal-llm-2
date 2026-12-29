"""tests/test_video_dataset.py — video dataset builder."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import video_dataset as VD  # noqa: E402


class TestVideoDataset(unittest.TestCase):
    def test_pairs_builder_exists(self):
        self.assertTrue(callable(VD.pairs_for_video))

    def test_video_sft_rows(self):
        p = os.path.join(ROOT, "data", "video-sft.jsonl")
        if not os.path.exists(p):
            self.skipTest("video-sft.jsonl nahi hai")
        import json
        rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        self.assertGreater(len(rows), 0)
        self.assertIn("prompt", rows[0])
        self.assertIn("response", rows[0])
