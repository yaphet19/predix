"""predix command line.
  predix dashboard          web UI
  predix run [--once]       scheduled collectors (or one pass)
  predix tick               one stateless pass with cadence guards (what GitHub Actions runs every 15 min)
  predix sync               pull the latest data pushed by the cloud collector (the dashboard does this automatically)
  predix backfill [YYYY-MM] majors history from Binance Vision
  predix train              walk-forward evaluation + final majors model
  predix train-memecoin [H] walk-forward evaluation of the memecoin module (H = horizon in hours, default 6)
  predix calibrate-memecoin [H]  is that model's confidence a probability, or only a ranking?
  predix daily              majors signals + paper-trading step (also runs daily inside `predix run`)
  predix research           regenerate research reports
  predix report             write data/site/index.html, a self-contained status page for any static host
  predix report3d           write data/site/3d.html, the paper book against its baselines as a 3D scene
  predix memory mine|show   find recurring patterns that hold up on later data, store them, list them
  predix memory long H DIR CUTOFF   the same at horizons of a day or more, outcomes from backfilled hourly candles
  predix live3d             write data/site/live.html, live majors and memecoins in 3D (display only)
  predix load-seed          load the committed history seed into an empty database (do this first on a fresh clone)
  predix export-seed        refresh data/seed/*.parquet from the live database
  predix check <chain> <address>
  predix health
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    cmd = argv[0] if argv else "help"
    if cmd == "dashboard":
        app = Path(__file__).with_name("dashboard") / "app.py"
        return subprocess.call([sys.executable, "-m", "streamlit", "run", str(app), *argv[1:]])
    if cmd == "check" and len(argv) == 3:
        from .safety.checks import fetch_facts, verdict
        facts = fetch_facts(argv[1], argv[2])
        v = verdict(facts)
        print(f"{v.verdict}  score={v.score}  symbol={facts.get('symbol')}")
        for x in v.fails: print("  FAIL:", x)
        for x in v.warns: print("  WARN:", x)
        for x in v.unknown: print("  UNKNOWN:", x)
        return 0 if v.verdict != "FAIL" else 2
    if cmd == "run":
        from .collector.scheduler import run
        run(once="--once" in argv)
        return 0
    if cmd == "tick":
        import logging
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
        from .collector.tick import tick
        logging.getLogger("httpx").setLevel(logging.WARNING)   # httpx logs full URLs, which for Helius include the key
        for k, v in tick().items(): print(f"{k:<20} {v}")
        return 0
    if cmd == "sync":
        from .remote import sync
        print(sync(force="--force" in argv)); return 0
    if cmd == "backfill":
        from .collector.backfill import majors
        majors(start_month=argv[1] if len(argv) > 1 else "2023-01")
        return 0
    if cmd == "train":
        from .models import walkforward as wf
        s = wf.run(); print(wf.report(s))
        return 0
    if cmd == "train-memecoin":
        from .models import memecoin_walkforward as mw
        h = float(argv[1]) if len(argv) > 1 else 6.0
        print(mw.report(mw.run(horizon_h=h)))
        return 0
    if cmd == "calibrate-memecoin":
        from .models import memecoin_walkforward as mw
        h = float(argv[1]) if len(argv) > 1 else 6.0
        print(mw.calibration_report(mw.calibration(horizon_h=h)))
        return 0
    if cmd == "daily":
        from .collector.scheduler import majors_cycle, mark
        majors_cycle(); print(mark())
        return 0
    if cmd == "research":
        from .research import majors_exploratory, memecoin_exploratory
        majors_exploratory.main(); print("wrote docs/research/01_exploratory_majors.md")
        memecoin_exploratory.main(); print("wrote docs/research/02_exploratory_memecoins.md")
        return 0
    if cmd == "memory":
        from . import memory as _m
        if len(sys.argv) > 2 and sys.argv[2] == "show":
            print(_m.remembered().to_string(index=False)); return 0
        if len(sys.argv) > 5 and sys.argv[2] == "long":       # predix memory long <hours> <candles-dir> <cutoff>
            r = _m.mine_long(float(sys.argv[3]), sys.argv[4], sys.argv[5])
            print(r.get("data")); print(_m.report(r)); return 0
        print(_m.report(_m.mine())); return 0
    if cmd == "live3d":
        from .live3d import main as _live3d; _live3d(); return 0
    if cmd == "report3d":
        from .report3d import main as _report3d; _report3d(); return 0
    if cmd == "report":
        from .report import main as _report; _report(); return 0
    if cmd == "export-seed":
        from .seed import export; export(); return 0
    if cmd == "load-seed":
        from .seed import load; load(replace="--replace" in argv); return 0
    if cmd == "health":
        from .dashboard.views.health import PROBES, _probe
        for row in PROBES:
            r = _probe(row)
            print(f"{r['status']:<5} {r['latency_ms']:>5}ms  {r['source']}")
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
