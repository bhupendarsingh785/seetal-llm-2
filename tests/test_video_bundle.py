"""tests/test_video_bundle.py — video bundle validator."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "video_bundle_check.py")


def test_video_bundle_check_passes():
    r = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr


def test_bundle_files_exist():
    for f in ("video-train-bundle.jsonl", "video-train-bundle-eval.jsonl", "video-bundle-meta.json"):
        assert os.path.exists(os.path.join(ROOT, "data", f)), f
