"""Export/import the whole database as Parquet so state can live in git instead of on one machine.

`predix export-seed` writes data/seed/*.parquet + manifest.json.  `predix load-seed` fills EMPTY tables from it (fresh clone).
`load(replace=True)` overwrites every table (used by the cloud runner and by the dashboard's remote sync).
Includes the paper-trading record on purpose: the track record is the deliverable, and the cloud runner must resume it.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .core import db
from .core.config import ROOT

SEED = ROOT / "data" / "seed"
TABLES = ["majors_ohlcv", "funding", "majors_metrics", "fear_greed", "tokens", "token_snapshots", "safety_checks", "holder_snapshots",
          "model_metrics", "predictions", "signals", "alerts", "derivatives_live", "paper_state", "paper_positions", "paper_trades",
          "paper_equity", "job_runs", "source_health"]


def _n(con, t: str) -> int:
    return int(con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])


def export(dest: Path | None = None) -> dict:
    dest = dest or SEED
    dest.mkdir(parents=True, exist_ok=True)
    con = db.connect()
    counts = {}
    try:
        con.execute("DELETE FROM source_health WHERE checked_at < now() - INTERVAL 7 DAY")   # keep the seed small
        for t in TABLES:
            p = dest / f"{t}.parquet"
            counts[t] = _n(con, t)
            con.execute(f"COPY (SELECT * FROM {t}) TO '{p}' (FORMAT PARQUET, COMPRESSION ZSTD)")
            print(t, counts[t], "rows", f"{p.stat().st_size / 1e6:.1f} MB")
    finally:
        con.close()
    manifest = dict(exported_at=datetime.now(timezone.utc).isoformat(), tables=counts)
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=1))
    return manifest


def load(src: Path | None = None, replace: bool = False) -> dict:
    src = src or SEED
    con = db.connect()
    loaded = {}
    try:
        con.execute("BEGIN")
        for t in TABLES:
            p = src / f"{t}.parquet"
            if not p.exists():
                continue
            if replace:
                con.execute(f"DELETE FROM {t}")
            elif _n(con, t) > 0:
                continue
            con.execute(f"INSERT INTO {t} SELECT * FROM read_parquet('{p}')")
            loaded[t] = _n(con, t)
            print("loaded", t, loaded[t])
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK"); raise
    finally:
        con.close()
    return loaded
