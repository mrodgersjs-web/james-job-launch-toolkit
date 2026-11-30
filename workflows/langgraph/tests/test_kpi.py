from datetime import datetime, timezone
from pathlib import Path

from james_launch import kpi

FIX = Path(__file__).parent / "fixtures" / "ledger"
NOW = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)


def test_fixture_kpi():
    k = kpi.compute("current", FIX, NOW)
    assert k["interviews"] == 1 and k["interviews_target"] == 2
    assert k["response_rate"] == 50.0
    assert k["networking_share"] == 71.4
    assert k["next_change"] == "raise applications"
    assert k["empty_ledger"] is False


def test_empty(tmp_path):
    k = kpi.compute("current", tmp_path, NOW)
    assert k["empty_ledger"] is True and k["interviews"] == 0 and k["response_rate"] == 0.0
