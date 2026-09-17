"""`predix run`: one process, all collectors on their cadences. Ctrl-C to stop."""
from __future__ import annotations

import logging
import time

from apscheduler.schedulers.background import BackgroundScheduler

from ..core.config import settings
from . import jobs
from ..paper import simulator
from ..signals import memecoin as mc_signals


def memecoin_cycle() -> None:
    """Publish the rules watchlist, then let the paper simulator act on it and mark to market."""
    simulator.init()
    n = len(mc_signals.publish())
    r = simulator.step_memecoins()
    logging.getLogger("predix").info("memecoin cycle: %d signals, paper %s", n, r)


def majors_cycle() -> None:
    from ..models.walkforward import MODEL_DIR
    from ..signals import majors as mj_signals
    if not (MODEL_DIR / "majors_lgbm_v1.joblib").exists():
        logging.getLogger("predix").warning("no majors model yet; run `predix train`")
        return
    simulator.init()
    jobs.majors_hourly()
    sig = mj_signals.publish()
    r = simulator.step_majors()
    logging.getLogger("predix").info("majors cycle: %d signals (%d buy-candidates), paper %s", len(sig), int((sig["action"] == "BUY-CANDIDATE").sum()), r)


def mark() -> None:
    simulator.init()
    simulator.mark_to_market()


def run(once: bool = False) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    log = logging.getLogger("predix")
    logging.getLogger("httpx").setLevel(logging.WARNING)   # httpx logs full URLs, which for Helius include the key
    if once:
        for name in ["discover", "snapshot_young", "safety_new", "holders", "majors_hourly", "derivatives", "fear_greed_daily"]:
            log.info("%s -> %s", name, getattr(jobs, name)())
        memecoin_cycle(); majors_cycle(); mark()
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
    sched.add_job(jobs.holders, "interval", minutes=s.get("holders", 15), id="holders")
    sched.add_job(memecoin_cycle, "interval", minutes=5, id="memecoin_cycle")
    sched.add_job(majors_cycle, "cron", hour=0, minute=20, id="majors_cycle")     # once a day after the daily bar closes
    sched.add_job(mark, "interval", minutes=15, id="mark_to_market")
    sched.start()
    for j in sched.get_jobs():
        if j.id != "majors_cycle":
            j.modify(next_run_time=__import__("datetime").datetime.now(__import__("datetime").timezone.utc))
    log.info("collector running with %d jobs; Ctrl-C to stop", len(sched.get_jobs()))
    try:
        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        sched.shutdown()
