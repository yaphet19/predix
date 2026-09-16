"""`predix backfill`: majors history from Binance Vision (spot 1h klines, funding, daily metrics)."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

import pandas as pd

from ..connectors import binance_vision as bv, markets
from ..core import db

log = logging.getLogger("predix.backfill")


def majors(start_month: str = "2023-01", symbols: list[str] | None = None, metrics_days: int = 120) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
    symbols = symbols or markets.MAJORS
    months = bv.month_range(start_month)
    for s in symbols:
        have = db.query("SELECT MAX(ts) AS m FROM majors_ohlcv WHERE symbol=? AND source='binance_vision'", [s]).iloc[0]["m"]
        for ym in months:
            if pd.notna(have) and ym < pd.Timestamp(have).strftime("%Y-%m"):
                continue
            k = bv.spot_klines_month(s, ym)
            if k is not None:
                if pd.notna(have):
                    k = k[k["ts"] > pd.Timestamp(have, tz="UTC")]
                db.insert_df("majors_ohlcv", k)
            f = bv.funding_month(s, ym)
            if f is not None:
                db.connect().execute("DELETE FROM funding WHERE symbol=? AND source='binance_vision' AND strftime(ts, '%Y-%m')=?", [s, ym]).close()
                db.insert_df("funding", f)
        # current month is not in the monthly archive yet: fill day by day up to yesterday
        have = db.query("SELECT MAX(ts) AS m FROM majors_ohlcv WHERE symbol=? AND source='binance_vision'", [s]).iloc[0]["m"]
        day = (pd.Timestamp(have, tz="UTC") + pd.Timedelta(days=1)).normalize() if pd.notna(have) else None
        while day is not None and day < pd.Timestamp.now(tz="UTC").normalize():
            k = bv.spot_klines_day(s, day.strftime("%Y-%m-%d"))
            if k is not None:
                db.insert_df("majors_ohlcv", k)
            day += pd.Timedelta(days=1)
        log.info("%s klines/funding done", s)
        # daily metrics (OI, long/short) for the last N days
        for d in range(metrics_days, 0, -1):
            day = (datetime.now(timezone.utc) - timedelta(days=d)).strftime("%Y-%m-%d")
            exists = db.query("SELECT COUNT(*) AS n FROM majors_metrics WHERE symbol=? AND CAST(ts AS DATE)=?", [s, day]).iloc[0]["n"]
            if exists:
                continue
            m = bv.metrics_day(s, day)
            if m is not None:
                db.insert_df("majors_metrics", m)
        log.info("%s metrics done", s)
