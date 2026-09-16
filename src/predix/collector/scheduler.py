"""`predix run`: one process, all collectors on their cadences. Ctrl-C to stop."""
from __future__ import annotations

import logging
import time

from apscheduler.schedulers.background import BackgroundScheduler

from ..core.config import settings
from . import jobs


def run(once: bool = False) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    log = logging.getLogger("predix")
    if once:
        for name in ["discover", "snapshot_young", "safety_new", "majors_hourly", "derivatives", "fear_greed_daily"]:
            log.info("%s -> %s", name, getattr(jobs, name)())
        return
    s = settings()["schedules_min"]
    sched = BackgroundScheduler(timezone="UTC", job_defaults={"coalesce": True, "max_instances": 1, "misfire_grace_time": 120})
    sched.add_job(jobs.discover, "interval", minutes=s["discovery"], id="discover")
    sched.add_job(jobs.snapshot_young, "interval", minutes=s["token_stats_young"], id="snapshot_young")
    sched.add_job(jobs.snapshot_old, "interval", minutes=s["token_stats_old"], id="snapshot_old")
    sched.add_job(jobs.safety_new, "interval", minutes=2, id="safety_new")
    sched.add_job(jobs.safety_recheck, "interval", minutes=10, id="safety_recheck")
    sched.add_job(jobs.majors_hourly, "interval", minutes=s["majors_ohlcv"], id="majors")
    sched.add_job(jobs.derivatives, "interval", minutes=s["derivatives"], id="derivatives")
    sched.add_job(jobs.fear_greed_daily, "interval", minutes=s["daily"], id="fng")
    sched.add_job(jobs.source_down_alerts, "interval", minutes=30, id="health_alerts")
    sched.start()
    for j in sched.get_jobs():
        j.modify(next_run_time=__import__("datetime").datetime.now(__import__("datetime").timezone.utc))
    log.info("collector running with %d jobs; Ctrl-C to stop", len(sched.get_jobs()))
    try:
        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        sched.shutdown()
