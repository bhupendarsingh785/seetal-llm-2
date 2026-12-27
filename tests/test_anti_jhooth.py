import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def test_ledger_refuses_verified_without_evidence():
    """VERIFIED_COMPLETE bina evidence -> CLI refuse (exit 2)."""
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "evidence_ledger.py"),
                        "--add", "fake test task", "--status", "VERIFIED_COMPLETE"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 2, r.stdout
    assert "RUKO" in r.stdout


def test_claim_check_flags_missing_file():
    import capability_registry as cr
    rows = [{"capability": "x", "state": "AVAILABLE_AND_VERIFIED", "component": "no_such_file_123.py",
             "evidence": "", "limitation": ""}]
    bad = cr.verify_claims(rows)
    assert bad and rows[0]["state"] == "IMPLEMENTED_BUT_BROKEN"


def test_verified_stale_detection():
    import platforms as pl
    ok, msg = pl._verified("kaggle", max_days=7)
    assert ok in (True, False, None)
    # agar file me date hai to msg me verified ya stale aana chahiye
    assert ("verified" in msg) or ("stale" in msg) or ("never" in msg)


def test_ledger_verify_passes_now():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "evidence_ledger.py"), "--verify"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
