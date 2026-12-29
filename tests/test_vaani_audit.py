"""tests/test_vaani_audit.py — VAANI log audit script."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import vaani_audit as A  # noqa: E402


class TestVaaniAudit(unittest.TestCase):
    def test_clean_log(self):
        t = ("Valid entries : 640\nSplit: train=608, val=32\n"
             "Epoch [2/2], Step [300/304], Mel Loss: 0.2\nValidation loss: 0.206\n"
             "Epoch [10/10], Step [608/608], Loss: 0.4\nFAILED: []\n"
             "Done. Listen to outputs in: x\n")
        r = A.audit(t)
        self.assertEqual(r["issue_count"], 0)

    def test_detects_stage2_incomplete(self):
        t = ("Valid entries : 640\nSplit: train=608, val=32\n"
             "Epoch [2/2], Step [300/304], Mel Loss: 0.2\n"
             "Epoch [7/10], Step [180/608], Loss: 0.5\n")
        r = A.audit(t)
        self.assertTrue(any("stage 2 adhoora" in i for i in r["issues"]))

    def test_detects_no_valid_entries(self):
        r = A.audit("Loaded 640 rows\n[ERROR] No valid entries.\n")
        self.assertTrue(any("No valid entries" in i for i in r["issues"]))


if __name__ == "__main__":
    unittest.main()
