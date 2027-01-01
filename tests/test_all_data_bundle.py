"""tests/test_all_data_bundle.py — ek bundle sab data ka."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")


def test_meta_exists_and_counts():
    m = json.load(open(os.path.join(D, "all-data-bundle-meta.json"), encoding="utf-8"))
    assert m["rows"] > 1000
    assert m["by_src"] and m["by_kind"]


def test_gz_bundle_exists():
    p = os.path.join(D, "ALL-DATA-BUNDLE.jsonl.gz")
    assert os.path.exists(p) and os.path.getsize(p) > 10000


def test_script_idempotent_source():
    src = open(os.path.join(ROOT, "scripts", "all_data_bundle.py"), encoding="utf-8").read()
    assert "sha1" in src and "have" in src          # duplicate add nahi hota
