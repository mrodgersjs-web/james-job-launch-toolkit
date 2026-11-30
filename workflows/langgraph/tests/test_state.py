from datetime import datetime

from james_launch.state import STATE_KEYS, JLState, mint_run_id


def test_keys():
    for k in STATE_KEYS:
        assert k in JLState.__annotations__
    assert len(STATE_KEYS) == 13


def test_same_minute_gets_b(tmp_path):
    now = datetime(2026, 11, 30, 9, 5)
    a = mint_run_id(tmp_path, "2026-11-30", now)
    (tmp_path / a).mkdir()
    assert a == "2026-11-30-0905"
    assert mint_run_id(tmp_path, "2026-11-30", now) == "2026-11-30-0905-b"
