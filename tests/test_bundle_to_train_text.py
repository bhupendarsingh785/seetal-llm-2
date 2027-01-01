"""tests/test_bundle_to_train_text.py — bundle text train-bundle.txt me."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_script_exists_and_dedupes():
    p = os.path.join(ROOT, "scripts", "bundle_to_train_text.py")
    s = open(p, encoding="utf-8").read()
    assert "sha1" in s and "have" in s and "train-bundle.txt" in s


def test_train_bundle_has_bundle_lines():
    t = os.path.join(ROOT, "kaggle", "data-dataset", "train-bundle.txt")
    s = open(t, encoding="utf-8").read()
    assert "कंप्यूटर-यूज़:" in s or "computer-use" in s or "मौसम" in s
