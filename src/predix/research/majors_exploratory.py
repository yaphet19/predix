"""Exploratory research on majors: what preceded good/bad 7-day outcomes? Writes docs/research/01_exploratory_majors.md.
Everything is computed from daily bars built from 1h klines; features use only data up to day t; outcome uses days t+1..t+7.
"""
from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pandas as pd

from ..core import db
from ..core.config import ROOT
from ..labels import triple_barrier

H, UP, DN, COST = 7, 8.0, 5.0, 0.10   # from config: 7d horizon, +8/-5, 0.1% per side


def load_daily() -> dict[str, pd.DataFrame]:
    k = db.query("SELECT symbol, ts, open, high, low, close, volume FROM majors_ohlcv WHERE source='binance_vision' ORDER BY symbol, ts")
    f = db.query("SELECT symbol, ts, funding_rate FROM funding ORDER BY symbol, ts")
    m = db.query("SELECT symbol, ts, open_interest, long_short_ratio, taker_buy_sell_ratio FROM majors_metrics ORDER BY symbol, ts")
    fng = db.query("SELECT ts, value FROM fear_greed ORDER BY ts")
    out = {}
    for s, g in k.groupby("symbol"):
        g = g.set_index(pd.to_datetime(g["ts"], utc=True))
        d = g.resample("1D").agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum")).dropna()
        if len(d) < 200:
            continue
        fs = f[f.symbol == s].set_index(pd.to_datetime(f[f.symbol == s]["ts"], utc=True))["funding_rate"].resample("1D").sum()
        d["funding_d"] = fs.reindex(d.index)            # daily sum of 8h fundings
        d["funding_3d_ann"] = d["funding_d"].rolling(3).mean() * 365 * 100
        ms = m[m.symbol == s].set_index(pd.to_datetime(m[m.symbol == s]["ts"], utc=True)).resample("1D").last()
        d["oi"] = ms["open_interest"].reindex(d.index)
        d["oi_chg_7d"] = d["oi"].pct_change(7)
        d["ls_ratio"] = ms["long_short_ratio"].reindex(d.index)
        fg = fng.set_index(pd.to_datetime(fng["ts"], utc=True))["value"].resample("1D").last()
        d["fng"] = fg.reindex(d.index).ffill()
        c = d["close"]
        d["r7"], d["r30"], d["r90"] = c.pct_change(7), c.pct_change(30), c.pct_change(90)
        d["vol30"] = c.pct_change().rolling(30).std() * np.sqrt(365)
        d["dist_90d_high"] = c / c.rolling(90).max() - 1
        lab = triple_barrier(d, H, UP, DN, COST)
        d["label"], d["fwd_ret"] = lab["label"], lab["ret"]
        d["fwd7_raw"] = c.shift(-H - 1) / d["open"].shift(-1) - 1   # plain 7d return from next open
        out[s] = d
    return out


def bucket_table(panel: pd.DataFrame, col: str, q: int = 5, name: str | None = None) -> pd.DataFrame:
    p = panel.dropna(subset=[col, "label"]).copy()
    p["bucket"] = pd.qcut(p[col], q, labels=[f"Q{i+1}" for i in range(q)], duplicates="drop")
    g = p.groupby("bucket", observed=True)
    t = pd.DataFrame({
        "n": g.size(), "hit_rate(+8 before -5)": g["label"].apply(lambda s: (s == 1).mean()),
        "stop_rate": g["label"].apply(lambda s: (s == -1).mean()), "avg_7d_ret_after_cost": g["fwd_ret"].mean(),
        "median_7d_ret": g["fwd_ret"].median(), f"avg_{col}": g[col].mean(),
    })
    t.index.name = name or col
    return t


def rule_backtest(panel: pd.DataFrame, cond: pd.Series) -> dict:
    """Non-overlapping 7d trades whenever cond true (one at a time per symbol), after costs."""
    trades = []
    for s, g in panel[cond].groupby("symbol"):
        last_exit = None
        for ts, r in g.iterrows():
            if last_exit is not None and ts <= last_exit:
                continue
            if pd.isna(r["fwd_ret"]):
                continue
            trades.append(r["fwd_ret"]); last_exit = ts + pd.Timedelta(days=H)
    t = np.array(trades)
    if len(t) == 0:
        return dict(n=0)
    wins, losses = t[t > 0], t[t <= 0]
    # equal-risk bookkeeping: each trade risks the same 1 unit, so P&L is additive (no compounding across 15 symbols)
    eq = np.cumsum(t); dd = (eq - np.maximum.accumulate(eq)).min()
    return dict(n=len(t), hit=(t > 0).mean(), avg_win=wins.mean() if len(wins) else 0, avg_loss=losses.mean() if len(losses) else 0,
                profit_factor=(wins.sum() / -losses.sum()) if len(losses) and losses.sum() < 0 else np.inf, avg_trade_ret=t.mean(),
                sum_ret_units=eq[-1], max_dd_units=dd)


def fmt(t: pd.DataFrame) -> str:
    t = t.copy()
    for c in t.columns:
        if "rate" in c or "ret" in c:
            t[c] = (t[c] * 100).round(2).astype(str) + "%"
        elif t[c].dtype.kind == "f":
            t[c] = t[c].round(3)
    return t.to_markdown()


READING = """
1. **Buying a large-cap coin on a random day and holding a week is a losing trade after costs.** Across 15 coins and 2023–2026, the +8% target
   was hit first only ~30–35% of the time, the −5% stop first ~55–60% of the time, and the average 7-day trade lost money. BTC itself is the
   exception among them (roughly break-even per trade) but even BTC's 7-day trades are a coin flip.
2. **Simple momentum does not work at a 7-day horizon on these coins.** "Price up over the last 30 days" gave a 39% hit rate, no better than
   random, and 2026 has been its worst year (25%). "Up over 30 days AND up over 7 days" is roughly break-even. This contradicts the popular
   belief that crypto trends are easy to ride short-term; the drawdowns inside trends are too deep for a −5% stop.
3. **Funding rates carry a weak, non-monotonic message.** Very negative funding (shorts paying) came with the best forward outcomes for BTC, and the
   most crowded-long bucket had both the highest hit rate and the highest stop rate: crowding means bigger moves in both directions, not a direction.
   Useful as a risk/volatility signal, not as a buy signal.
4. **Fear & Greed is the only simple rule with a profit factor above 1 in this sample** (buying when the index is under 30: 45% hit rate, PF ~1.1).
   That is a mild contrarian effect, not a strategy: the edge is small, it fires in clusters during crashes, and it would have sat in a −84%-of-position
   drawdown. Treat it as one regime input.
5. **The honest baseline is holding BTC.** Over this window it returned several hundred percent with a −53% drawdown; no 7-day in-and-out rule here came
   close in total return. Any majors "signal" this system publishes must be judged against that, which is why the paper-trading page shows hold-BTC next to
   the system at all times.
6. **Consequence for the product:** the majors module ships as regime context (RISK-ON / RISK-OFF, funding extremes, sentiment) and a WATCH list, not as a source
   of short-term buy signals, unless a later model beats these baselines out-of-sample after costs. The Model Performance page states the current verdict.
"""


def main() -> str:
    data = load_daily()
    panel = pd.concat([d.assign(symbol=s) for s, d in data.items()])
    panel = panel[panel.index >= "2023-01-01"]
    btc = data["BTC"]
    lines = [f"# Exploratory research: majors (7-day horizon)\n", f"_Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Symbols: {', '.join(data)}. "
             f"Daily bars {panel.index.min():%Y-%m-%d} to {panel.index.max():%Y-%m-%d}, {len(panel):,} symbol-days._\n",
             "**Label**: from the next day's open, did price rise +8% before falling -5% within 7 days? Costs 0.1% per side are deducted. "
             "A 'hit rate' is the share of days where +8% came first; 'stop rate' where -5% came first; the rest expired flat.\n"]
    base = panel.dropna(subset=["label"])
    lines += ["## 1. Base rates (what happens if you buy on a random day)\n",
              fmt(base.groupby("symbol").agg(n=("label", "size"), hit_rate=("label", lambda s: (s == 1).mean()), stop_rate=("label", lambda s: (s == -1).mean()),
                                              avg_7d_ret_after_cost=("fwd_ret", "mean"))), ""]
    bh = btc["close"]; bh = bh[bh.index >= "2023-01-01"]
    lines += [f"\n**Hold-BTC baseline** over the same window: {(bh.iloc[-1]/bh.iloc[0]-1)*100:+.0f}% total, "
              f"max drawdown {((bh/bh.cummax()-1).min())*100:.0f}%, annualized vol {bh.pct_change().std()*np.sqrt(365)*100:.0f}%.\n"]
    lines += ["## 2. Momentum: trailing return buckets → next 7 days\n", "Trailing 30-day return, quintiles (Q1 = worst past month, Q5 = best):\n", fmt(bucket_table(panel, "r30")), "",
              "Trailing 7-day return:\n", fmt(bucket_table(panel, "r7")), "", "Distance from 90-day high (Q1 = furthest below the high):\n", fmt(bucket_table(panel, "dist_90d_high")), ""]
    lines += ["## 3. Funding rate: are crowded longs punished?\n", "3-day average funding, annualized (Q5 = longs paying the most):\n", fmt(bucket_table(panel, "funding_3d_ann")), ""]
    if panel["oi_chg_7d"].notna().sum() > 200:
        lines += ["## 4. Open interest growth (7-day change in OI)\n", fmt(bucket_table(panel, "oi_chg_7d")), "",
                  "Long/short account ratio (Q5 = most accounts long):\n", fmt(bucket_table(panel, "ls_ratio")), ""]
    lines += ["## 5. Fear & Greed (BTC only)\n", fmt(bucket_table(btc[btc.index >= "2023-01-01"].assign(symbol="BTC"), "fng", q=4)), ""]
    lines += ["## 6. Simple rule baselines (walk-through, non-overlapping 7-day trades, after costs)\n",
              "Each trade risks one unit, so `sum_ret_units` is the total return in units of position size (e.g. 2.5 = +250% of one position's size over the whole period, "
              "not compounded) and `max_dd_units` is the worst peak-to-trough in the same units. Compare with holding BTC, which made several units over the same window.\n"]
    rules = {
        "Random (all days)": pd.Series(True, index=panel.index),
        "Momentum: r30 > 0": panel["r30"] > 0,
        "Momentum: r30 > 0 and r7 > 0": (panel["r30"] > 0) & (panel["r7"] > 0),
        "Momentum + funding not extreme (< 30% ann.)": (panel["r30"] > 0) & (panel["funding_3d_ann"] < 30),
        "Mean-reversion: r7 < -10%": panel["r7"] < -0.10,
        "Contrarian funding: 3d funding negative": panel["funding_3d_ann"] < 0,
        "Fear: F&G < 30": panel["fng"] < 30,
        "Greed: F&G > 70": panel["fng"] > 70,
    }
    rows = []
    for name, cond in rules.items():
        r = rule_backtest(panel, cond.fillna(False)); r["rule"] = name; rows.append(r)
    rt = pd.DataFrame(rows).set_index("rule")
    lines += [fmt(rt), "", "Per-year hit rate for the momentum rule (stability check):\n"]
    mom = panel[(panel["r30"] > 0).fillna(False)].dropna(subset=["label"])
    lines += [fmt(mom.groupby(mom.index.year).agg(n=("label", "size"), hit_rate=("label", lambda s: (s == 1).mean()), avg_7d_ret_after_cost=("fwd_ret", "mean"))), ""]
    lines += ["## 7. Plain-language reading (written after reviewing the tables above; re-check when they are regenerated)\n", READING]
    text = "\n".join(lines)
    (ROOT / "docs/research/01_exploratory_majors.md").write_text(text)
    return text


if __name__ == "__main__":
    print(main())
