import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import reasoning_basics as rb


def test_order_events():
    ev = [("2026-12-27T10:00:00", "b"), ("2026-12-27T09:00:00", "a"), ("2026-12-27T11:00:00", "c")]
    assert rb.order_events(ev) == ["a", "b", "c"]


def test_duration():
    assert rb.duration_s("2026-12-27T09:00:00", "2026-12-27T09:01:30") == 90


def test_relative_position():
    a = (0, 0, 10, 10)
    assert rb.relative_position(a, (20, 0, 10, 10)) == "right"
    assert rb.relative_position(a, (-20, 0, 10, 10)) == "left"
    assert rb.relative_position(a, (0, 30, 10, 10)) == "below"
    assert rb.relative_position(a, (0, -30, 10, 10)) == "above"
    assert rb.relative_position(a, (5, 5, 10, 10)) == "overlap"


def test_check_claim():
    st, ev = rb.check_claim("voice_health 17/17")
    assert st in (None, "VERIFIED_COMPLETE")
