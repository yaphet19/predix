"""Export/import a compact seed of the database so a fresh clone starts with history instead of an empty DB.
`predix export-seed` writes data/seed/*.parquet (committed to git, a few MB); `predix load-seed` loads them into an empty table.
"""
from __future__ import annotations

from pathlib import Path

from .core import db
from .core.config import ROOT

SEED = ROOT / "data" / "seed"
TABLES = ["majors_ohlcv", "funding", "majors_metrics", "fear_greed", "tokens", "token_snapshots", "safety_checks", "model_metrics", "predictions", "source_health"]


def export() -> None:
    SEED.mkdir(parents=True, exist_ok=True)
    con = db.connect(read_only=True)
    for t in TABLES:
        con.execute(f"COPY (SELECT * FROM {t}) TO '{SEED / (t + '.parquet')}' (FORMAT PARQUET, COMPRESSION ZSTD)")
        print(t, f"{(SEED / (t + '.parquet')).stat().st_size / 1e6:.1f} MB")
    con.close()


def load() -> None:
    con = db.connect()
    for t in TABLES:
        p = SEED / f"{t}.parquet"
        if p.exists() and con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] == 0:
            con.execute(f"INSERT INTO {t} SELECT * FROM read_parquet('{p}')")
            print("loaded", t, con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
    con.close()
