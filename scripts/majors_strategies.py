"""Two textbook majors strategies, scored on the data Predix already has. Fixed settings, nothing tuned.

  trend  hold a coin while its daily close is above its N-day average, else cash; N = 20, 50, 100 all reported,
         and "blend", a third of the money on each, which is what the paper book runs so no N was picked.
         Equal weight over the 15 majors, 0.10% taker fee per side on every change. Long only (advisory, no shorts).
  carry  own the coin and short the same amount of its perpetual future, so price moves cancel and the funding
         payments are the return. On while the past 7 days of funding averaged above zero. 4 x 0.10% to switch on
         and off (two legs, in and out). Return is per dollar of notional.

  python scripts/majors_strategies.py [duckdb]

Signal at day t's close is applied to the return from t to t+1, so nothing uses a price it could not have seen.
"""
from __future__ import annotations

import sys

import duckdb
import numpy as np
import pandas as pd

FEE = 0.001


def closes(con) -> pd.DataFrame:
    # Hourly Binance history to 15 Sep 2026, then Coinbase dailies (the collector's live source) to today.
    h = con.execute("""SELECT symbol, date_trunc('day', ts) d, arg_max(close, ts) c FROM majors_ohlcv
                       WHERE source = 'binance_vision' GROUP BY 1, 2""").df()
    d = con.execute("""SELECT symbol, date_trunc('day', ts) d, arg_max(close, ts) c FROM majors_ohlcv
                       WHERE source = 'coinbase' GROUP BY 1, 2""").df()
    px = pd.concat([h, d[d.d > h.d.max()]]).pivot(index="d", columns="symbol", values="c").sort_index()
    return px.asfreq("D").ffill(limit=3)          # shortcut: fills short gaps; a coin missing longer stays NaN


def trend(px: pd.DataFrame, n: int) -> pd.Series:
    on = (px > px.rolling(n).mean()).astype(float).where(px.notna())
    r = px.pct_change(fill_method=None)
    held = on.shift(1)                             # decided at yesterday's close
    cost = held.diff().abs() * FEE
    return ((held * r) - cost).mean(axis=1, skipna=True).dropna()


def carry(con) -> pd.Series:
    f = con.execute("""SELECT symbol, date_trunc('day', ts) d, sum(funding_rate) f FROM funding GROUP BY 1, 2""").df()
    f = f.pivot(index="d", columns="symbol", values="f").sort_index()
    on = (f.rolling(7).mean() > 0).astype(float).where(f.notna())
    held = on.shift(1)
    cost = held.diff().abs() * 2 * FEE            # spot and perp, each way
    return ((held * f) - cost).mean(axis=1, skipna=True).dropna()


def table(series: dict[str, pd.Series]) -> pd.DataFrame:
    periods = {"2023": ("2023", "2023"), "2024": ("2024", "2024"), "2025": ("2025", "2025"),
               "2026 to date": ("2026", "2026"), "paper period": ("2026-09-16", "2026-12-31")}
    rows = {}
    for name, s in series.items():
        row = {}
        for p, (a, b) in periods.items():
            x = s.loc[a:b]
            row[p] = f"{(1 + x).prod() - 1:+.1%}" if len(x) > 20 else "n/a"
        eq = (1 + s).cumprod()
        row["whole span"] = f"{(1 + s).prod() - 1:+.0%}"
        row["worst drop"] = f"{(eq / eq.cummax() - 1).min():.0%}"
        rows[name] = row
    return pd.DataFrame(rows).T


def main() -> None:
    con = duckdb.connect(sys.argv[1] if len(sys.argv) > 1 else "data/predix.duckdb", read_only=True)
    px = closes(con)
    r = px.pct_change(fill_method=None)
    s = {"hold all 15": r.mean(axis=1, skipna=True).dropna(), "hold BTC": r["BTC"].dropna()}
    for n in (20, 50, 100):
        s[f"trend {n}d"] = trend(px, n)
    s["trend blend"] = pd.concat([s[f"trend {n}d"] for n in (20, 50, 100)], axis=1).mean(axis=1)   # no pick of N
    s["funding carry"] = carry(con)
    print(table(s).to_string())


if __name__ == "__main__":
    main()
