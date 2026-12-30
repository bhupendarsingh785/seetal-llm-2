"""tests/test_sft_masked.py — masked SFT dataset (response-only loss)."""
import os
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NPZ = os.path.join(ROOT, "data", "sft-masked.npz")


class TestSftMasked(unittest.TestCase):
    def test_npz_exists_and_shapes(self):
        self.assertTrue(os.path.exists(NPZ), "sft-masked.npz missing")
        z = np.load(NPZ)
        X, Y, v = z["X"], z["Y"], z["val"]
        self.assertEqual(X.shape, Y.shape)
        self.assertEqual(X.shape[1], 256)
        self.assertEqual(X.shape[0], 1241)
        self.assertGreater(int(v.sum()), 50)

    def test_prompt_positions_masked(self):
        z = np.load(NPZ)
        Y = z["Y"]
        # har sample me shuru ke kuch labels -100 (prompt), phir asli token
        for i in range(0, 50):
            row = Y[i]
            self.assertEqual(int(row[0]), -100)
            self.assertTrue((row != -100).any(), f"row {i} me koi loss token nahi")

    def test_builder_script_exists(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "sft_dataset.py")))

    def test_train_script_uses_masked(self):
        s = open(os.path.join(ROOT, "kaggle", "seetal_train_gpu.py"), encoding="utf-8").read()
        self.assertIn("sft-masked.npz", s)
