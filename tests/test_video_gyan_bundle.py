"""tests/test_video_gyan_bundle.py — video/song/movie gyan bundle me hai."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "kaggle", "data-dataset", "train-bundle.txt")


def test_bundle_has_video_gyan():
    s = open(B, encoding="utf-8").read()
    assert "गाना:" in s and "वीडियो:" in s and "फिल्म:" in s and "ट्रेंड:" in s
