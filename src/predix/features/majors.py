"""Point-in-time daily features for majors. `build(as_of)` uses only rows with ts <= as_of.

Every feature at day t is a function of closes/fundings/metrics up to and including day t.
The label for day t (built separately) uses days t+1..t+7. Tests assert that appending future
rows does not change past features.
"""
from __future__ import annotations

from datetime import datetime

import numpy as np
import pandas as pd

from ..core import db

FEATURES = ["r1", "r3", "r7", "r14", "r30", "r90", "vol7", "vol30", "dist_90d_high", "dist_30d_low", "volu_z20",
            "funding_3d_ann", "funding_7d_ann", "oi_chg_7d", "ls_ratio", "fng", "fng_chg_7d", "btc_r7", "btc_r30", "rel_btc_30"]


def daily_bars(as_of: datetime | None = None, symbols: list[str] | None = None) -> pd.DataFrame:
    """Daily OHLCV per symbol from stored 1h bars (Binance Vision history + Coinbase live), point-in-time."""
    where = "WHERE ts <= ?" if as_of else ""
    params = [as_of] if as_of else []
    k = db.query(f"""SELECT symbol, ts, open, high, low, close, volume, source FROM majors_ohlcv {where} ORDER BY symbol, ts""", params)
    if symbols:
        k = k[k.symbol.isin(symbols)]
    out = []
    for s, g in k.groupby("symbol"):
        g = g.set_index(pd.to_datetime(g["ts"], utc=True))
        # prefer binance history; fall back to coinbase daily rows where history is absent
        bv = g[g.source == "binance_vision"]
        d = bv.resample("1D").agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum")).dropna()
        cb = g[g.source == "coinbase"]
        if not cb.empty:
            cbd = cb.resample("1D").agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum")).dropna()
            d = pd.concat([d, cbd[cbd.index > (d.index.max() if len(d) else pd.Timestamp.min.tz_localize("UTC"))]])
        d["symbol"] = s
        out.append(d)
    return pd.concat(out) if out else pd.DataFrame()


def build(as_of: datetime | None = None, symbols: list[str] | None = None) -> pd.DataFrame:
    bars = daily_bars(as_of, symbols)
    if bars.empty:
        return bars
    where = "WHERE ts <= ?" if as_of else ""
    params = [as_of] if as_of else []
    f = db.query(f"SELECT symbol, ts, funding_rate FROM funding {where} ORDER BY ts", params)
    m = db.query(f"SELECT symbol, ts, open_interest, long_short_ratio FROM majors_metrics {where} ORDER BY ts", params)
    fng = db.query(f"SELECT ts, value FROM fear_greed {where} ORDER BY ts", params)
    fng = fng.set_index(pd.to_datetime(fng["ts"], utc=True))["value"].resample("1D").last().ffill() if not fng.empty else pd.Series(dtype=float)

    btc = bars[bars.symbol == "BTC"]["close"]
    btc_r7, btc_r30 = btc.pct_change(7), btc.pct_change(30)
    frames = []
    for s, d in bars.groupby("symbol"):
        d = d.copy()
        c = d["close"]
        for n in (1, 3, 7, 14, 30, 90):
            d[f"r{n}"] = c.pct_change(n)
        d["vol7"] = c.pct_change().rolling(7).std() * np.sqrt(365)
        d["vol30"] = c.pct_change().rolling(30).std() * np.sqrt(365)
        d["dist_90d_high"] = c / c.rolling(90).max() - 1
        d["dist_30d_low"] = c / c.rolling(30).min() - 1
        lv = np.log1p(d["volume"] * c)
        d["volu_z20"] = (lv - lv.rolling(20).mean()) / lv.rolling(20).std()
        fs = f[f.symbol == s]
        if not fs.empty:
            fd = fs.set_index(pd.to_datetime(fs["ts"], utc=True))["funding_rate"].resample("1D").sum().reindex(d.index)
            d["funding_3d_ann"] = fd.rolling(3).mean() * 365 * 100
            d["funding_7d_ann"] = fd.rolling(7).mean() * 365 * 100
        else:
            d["funding_3d_ann"] = d["funding_7d_ann"] = np.nan
        ms = m[m.symbol == s]
        if not ms.empty:
            md = ms.set_index(pd.to_datetime(ms["ts"], utc=True)).resample("1D").last().reindex(d.index)
            d["oi_chg_7d"] = md["open_interest"].pct_change(7)
            d["ls_ratio"] = md["long_short_ratio"]
        else:
            d["oi_chg_7d"] = d["ls_ratio"] = np.nan
        d["fng"] = fng.reindex(d.index) if len(fng) else np.nan
        d["fng_chg_7d"] = d["fng"].diff(7)
        d["btc_r7"] = btc_r7.reindex(d.index)
        d["btc_r30"] = btc_r30.reindex(d.index)
        d["rel_btc_30"] = d["r30"] - d["btc_r30"]
        d["atr14"] = (d["high"] - d["low"]).rolling(14).mean() / c
        frames.append(d)
    return pd.concat(frames)
