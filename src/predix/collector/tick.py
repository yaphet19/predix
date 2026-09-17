"""`predix tick`: one stateless pass for runners that cannot keep a process alive (GitHub Actions, cron).

Every job has a minimum interval; a job runs only if its last recorded run (table job_runs) is older than that.
Running `tick` every 15 minutes therefore reproduces the cadences of `predix run` closely enough:
discovery/snapshots/safety/watchlist every tick, majors bars hourly, Fear & Greed daily, the majors signal + paper
cycle once per UTC day after 00:20 (when the daily bar has closed).
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

import pandas as pd

from ..core import db
from . import jobs, scheduler

log = logging.getLogger("predix.tick")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _last(job: str) -> datetime | None:
    r = db.query("SELECT MAX(ran_at) AS m FROM job_runs WHERE job=?", [job]).iloc[0]["m"]
    return None if pd.isna(r) else pd.Timestamp(r).tz_localize("UTC").to_pydatetime()


def _due(job: str, every_min: float, now: datetime) -> bool:
    last = _last(job)
    return last is None or now - last >= timedelta(minutes=every_min)


def _majors_cycle_due(now: datetime) -> bool:
    """Once per UTC day, not before 00:20 (the daily bar must be closed)."""
    if now.hour == 0 and now.minute < 20:
        return False
    last = _last("majors_cycle")
    return last is None or last.date() < now.date()


# job name -> (callable, minimum minutes between runs)
PLAN = [
    ("discover", jobs.discover, 0), ("snapshot_young", jobs.snapshot_young, 0), ("safety_new", jobs.safety_new, 0),
    ("safety_recheck", jobs.safety_recheck, 9), ("holders", jobs.holders, 14), ("derivatives", jobs.derivatives, 14),
    ("snapshot_old", jobs.snapshot_old, 59), ("majors_hourly", jobs.majors_hourly, 59), ("source_down_alerts", jobs.source_down_alerts, 29),
    ("fear_greed_daily", jobs.fear_greed_daily, 23 * 60), ("memecoin_cycle", scheduler.memecoin_cycle, 0), ("mark", scheduler.mark, 0),
]


def tick(now: datetime | None = None, plan=None) -> dict[str, str]:
    now = now or _now()
    ran: dict[str, str] = {}
    for name, fn, every in (plan or PLAN):
        if not _due(name, every, now):
            continue
        try:
            res = fn()
        except Exception as e:                       # one failing job never stops the pass
            res = f"error: {e}"
            log.warning("%s failed: %s", name, e)
        ran[name] = str(res)
        db.insert_df("job_runs", pd.DataFrame([dict(job=name, ran_at=now, result=str(res)[:200])]))
    if plan is None and _majors_cycle_due(now):
        try:
            scheduler.majors_cycle(); res = "ok"
        except Exception as e:
            res = f"error: {e}"; log.warning("majors_cycle failed: %s", e)
        ran["majors_cycle"] = res
        db.insert_df("job_runs", pd.DataFrame([dict(job="majors_cycle", ran_at=now, result=res)]))
    con = db.connect(); con.execute("DELETE FROM job_runs WHERE ran_at < now() - INTERVAL 30 DAY"); con.close()
    return ran
