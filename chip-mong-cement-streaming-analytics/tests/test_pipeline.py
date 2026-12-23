import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import json
import sqlite3
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from consumer import handle
from offline_demo import replay
from producer import dispatches, feed, generate
from report import brief, commercial, generate_report, operations, snapshot
from storage import PROD, SALES, connection, ingest


def test_replay_and_bad_event(tmp_path):
    db = connection(tmp_path / "test.db")
    event = generate(1)[0]
    assert ingest(db, event) == "inserted"
    assert ingest(db, event) == "duplicate"
    assert ingest(db, {**event, "event_id": "bad", "tonnes": -1}) == "rejected"
    assert db.execute("SELECT COUNT(*) FROM readings").fetchone()[0] == 1
    assert db.execute("SELECT COUNT(*) FROM rejected_events").fetchone()[0] == 1
    db.close()


def test_replay_accounting(tmp_path):
    db = connection(":memory:")
    assert replay(db) == dict(inserted=144, corrected=1, duplicate=1, rejected=1)
    assert replay(db) == dict(duplicate=146, rejected=1)
    r, s, n = snapshot(db)
    assert (len(r), len(s), n) == (60, 84, 1)
    assert s.net_usd.sum() == 382673
    assert commercial(s).loc["East"].after_freight.diff().iloc[-1] == 80
    assert len(operations(r)[1]) == 4
    assert "+80.00" in generate_report(db, tmp_path)
    db.close()


def test_partial():
    db = connection(":memory:")
    for topic, e in list(feed())[:-3]:
        ingest(db, e, topic)
    assert "Hold" in brief(*snapshot(db))
    db.close()


def test_late_and_conflicting():
    db = connection(":memory:")
    e = next(dispatches())
    assert ingest(db, dict(e, revision=2, sold_t=75), SALES) == "inserted"
    assert ingest(db, e, SALES) == "stale"
    assert ingest(db, dict(e, revision=2), SALES) == "rejected"
    assert snapshot(db)[1].sold_t.item() == 75
    db.close()


def test_local_midnight():
    db = connection(":memory:")
    e = dict(next(dispatches()), event_ts="2025-10-05T17:00:00Z")
    assert ingest(db, e, SALES) == "inserted"
    assert snapshot(db)[1].day.item() == "2025-10-06"
    db.close()


def test_zero_output_and_duplicate_hour():
    db = connection(":memory:")
    e = dict(generate(1)[0], tonnes=0)
    assert ingest(db, e) == "inserted"
    assert ingest(db, dict(e, event_id="other")) == "rejected"
    table, queue = operations(snapshot(db)[0])
    assert len(queue) == 1 and table.kwh_per_t.isna().all()
    db.close()


@pytest.mark.parametrize(
    "value",
    [
        b"bad json",
        b"\xff",
        b"null",
        dict(generate(1)[0], tonnes=True),
        dict(generate(1)[0], schema_version=2),
        dict(generate(1)[0], downtime_min=61),
    ],
)
def test_quarantine(value):
    db = connection(":memory:")
    assert ingest(db, value) == "rejected"
    assert snapshot(db)[2] == 1
    db.close()


def test_offset_after_persistence():
    db = connection(":memory:")
    msg = SimpleNamespace(
        value=json.dumps(generate(1)[0]).encode(), partition=1, offset=17, topic=PROD
    )
    consumer = Mock()
    consumer.commit.side_effect = RuntimeError("simulated lost acknowledgement")
    with pytest.raises(RuntimeError):
        handle(db, consumer, msg)
    consumer.commit.side_effect = None
    assert handle(db, consumer, msg) == "duplicate"
    tp, meta = next(iter(consumer.commit.call_args.args[0].items()))
    assert (tp.partition, meta.offset) == (1, 18)
    db.close()
    consumer.reset_mock()
    with pytest.raises(sqlite3.ProgrammingError):
        handle(db, consumer, msg)
    consumer.commit.assert_not_called()


def test_dashboard(tmp_path, monkeypatch):
    import storage
    from streamlit.testing.v1 import AppTest

    original = storage.connection
    path = tmp_path / "dashboard.db"
    monkeypatch.setattr(storage, "connection", lambda: original(path))
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "src/dashboard.py")
    ).run(timeout=25)
    assert app.info and not app.exception
    db = original(path)
    replay(db)
    db.close()
    app.run(timeout=25)
    assert not app.exception and app.metric[1].value == "USD 382,673"
    app.selectbox[0].select("East")
    app.selectbox[1].select("2025-10-06")
    app.run(timeout=25)
    assert not app.exception and [x.value for x in app.metric] == [
        "875 t",
        "USD 63,854",
        "USD 72.98/t",
    ]
