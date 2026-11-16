from datetime import datetime, timedelta, timezone

from predix.collector import tick as T
from predix.core import db


def test_tick_respects_minimum_intervals_and_survives_failures(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    calls = {"a": 0, "b": 0, "c": 0}

    def a(): calls["a"] += 1; return "ok"
    def b(): calls["b"] += 1; return 1
    def c(): calls["c"] += 1; raise RuntimeError("source down")

    plan = [("a", a, 0), ("b", b, 59), ("c", c, 0)]
    # Relative to today, not a fixed date: tick() prunes job_runs older than 30 days, so a hard-coded date passes
    # for a month and then silently deletes its own rows, which is how this test started failing in November.
    t0 = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) - timedelta(days=1)
    r1 = T.tick(t0, plan)
    assert set(r1) == {"a", "b", "c"} and r1["c"].startswith("error")
    T.tick(t0 + timedelta(minutes=15), plan)
    assert calls == {"a": 2, "b": 1, "c": 2}          # b is hourly, a and c run every tick, c's failure did not stop a
    T.tick(t0 + timedelta(minutes=60), plan)
    assert calls["b"] == 2
    assert len(db.query("SELECT * FROM job_runs")) == 8


def test_majors_cycle_once_per_day_after_0020(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    assert not T._majors_cycle_due(datetime(2026, 9, 17, 0, 5, tzinfo=timezone.utc))
    assert T._majors_cycle_due(datetime(2026, 9, 17, 0, 25, tzinfo=timezone.utc))
    import pandas as pd
    db.insert_df("job_runs", pd.DataFrame([dict(job="majors_cycle", ran_at=datetime(2026, 9, 17, 0, 25, tzinfo=timezone.utc), result="ok")]))
    assert not T._majors_cycle_due(datetime(2026, 9, 17, 23, 0, tzinfo=timezone.utc))
    assert T._majors_cycle_due(datetime(2026, 9, 18, 1, 0, tzinfo=timezone.utc))
