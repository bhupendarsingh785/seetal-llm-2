"""tests/test_video_audit.py — video audit script."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import video_audit as VA  # noqa: E402


class TestVideoAudit(unittest.TestCase):
    def test_audit_callable(self):
        self.assertTrue(callable(VA.audit))

    def test_script_exists(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "video_audit.py")))


class TestVisionStrengthened(unittest.TestCase):
    def test_continuity_and_avsync_exist(self):
        import vision
        self.assertTrue(callable(getattr(vision, "continuity", None)))
        self.assertTrue(callable(getattr(vision, "av_sync", None)))


class TestPhysicsStats(unittest.TestCase):
    def test_physics_stats_exists(self):
        import vision
        self.assertTrue(callable(getattr(vision, "physics_stats", None)))
