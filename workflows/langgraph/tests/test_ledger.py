import threading

import pytest

from james_launch import ledger


def test_concurrent_appends_keep_every_row(tmp_path):
    def w(k):
        for i in range(25):
            ledger.append("touches", {"type": "note", "note": f"{k}-{i}"}, tmp_path)
    ts = [threading.Thread(target=w, args=(k,)) for k in range(4)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    rows = ledger.read("touches", tmp_path)
    assert len(rows) == 100 and (tmp_path / ".lock").exists()


def test_unknown_name(tmp_path):
    with pytest.raises(ValueError):
        ledger.append("nope", {}, tmp_path)
