"""tests/test_vaani_pipeline.py — VAANI dataset / eval / voices / train readiness."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import vaani_dataset as vd  # noqa: E402
import vaani_eval as ve  # noqa: E402
import vaani_train as vt  # noqa: E402
import vaani_voices as vv  # noqa: E402


class TestDataset(unittest.TestCase):
    def test_resample_changes_length(self):
        x = np.zeros(22050, dtype=np.float32)
        y = vd.resample_linear(x, 22050, 24000)
        self.assertEqual(len(y), 24000)

    def test_resample_same_rate_identity(self):
        x = np.ones(100, dtype=np.float32)
        y = vd.resample_linear(x, 24000, 24000)
        self.assertEqual(len(y), 100)

    def test_join_clips_reaches_min_dur(self):
        clips = [(np.zeros(24000, dtype=np.float32), "a"),
                 (np.zeros(24000, dtype=np.float32), "b"),
                 (np.zeros(24000, dtype=np.float32), "c")]
        out = vd.join_clips(clips, 2.0)
        self.assertGreaterEqual(len(out), 1)
        self.assertGreaterEqual(len(out[0][0]) / 24000, 2.0)
        self.assertIn("a", out[0][1])


class TestEval(unittest.TestCase):
    def test_basic_metrics_silence(self):
        x = np.zeros(24000, dtype=np.float32)
        m = ve.basic_metrics(x, 24000)
        self.assertEqual(m["dur"], 1.0)
        self.assertEqual(m["silence_ratio"], 1.0)

    def test_basic_metrics_tone(self):
        t = np.arange(24000) / 24000.0
        x = (0.5 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
        m = ve.basic_metrics(x, 24000)
        self.assertLess(m["silence_ratio"], 0.1)
        self.assertLess(m["clip_ratio"], 0.01)

    def test_empty(self):
        m = ve.basic_metrics(np.zeros(0, dtype=np.float32), 24000)
        self.assertEqual(m["dur"], 0.0)


class TestVoices(unittest.TestCase):
    def test_at_least_30_voices(self):
        data = vv.load()
        self.assertGreaterEqual(len(data["voices"]), 30)

    def test_validate_ok(self):
        self.assertEqual(vv.validate(vv.load()), [])

    def test_find(self):
        self.assertIsNotNone(vv.find("sita", vv.load()))

    def test_find_missing(self):
        self.assertIsNone(vv.find("nobody_xyz", vv.load()))

    def test_validate_catches_dupes(self):
        d = {"voices": [{"id": "a", "gender": "f", "teacher": "kokoro", "pitch_st": 0, "rate": 1.0}] * 31}
        self.assertIn("duplicate id", vv.validate(d))


class TestTrain(unittest.TestCase):
    def test_readiness_keys(self):
        r = vt.readiness()
        self.assertIn("dataset", r)
        self.assertIn("gpu", r)
        self.assertIn("ready", r)

    def test_plan_nonempty(self):
        self.assertGreaterEqual(len(vt.PLAN), 3)


if __name__ == "__main__":
    unittest.main()
