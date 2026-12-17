"""Does Polymarket's 5-minute "Bitcoin Up or Down" market reprice more slowly than Binance spot?

This is the claim behind the viral "Claude Code trading bot" posts: the short up/down markets lag the spot
exchange, so a bot that watches Binance can buy the right side before Polymarket catches up.

Read-only and on paper. It reads two public feeds, places nothing, and needs no key or wallet.

  collect [minutes]   sample Binance BTC mid and the Polymarket Up book about once a second -> data/research/
  analyze             measure the lag, then paper-trade the rule at the quoted ask/bid and report it

Fair value: Up wins if the price at the end is at or above the price at the start. With the start price S0,
spot S, per-second volatility sigma and tau seconds left, P(Up) = Phi(ln(S/S0) / (sigma * sqrt(tau))).

Known gaps, stated rather than hidden: the market resolves on Chainlink's BTC stream, not Binance, and S0 here
is the Binance mid at the first sample of the window, so there is basis error near 50%. Fills assume the top
of the book is there for us, with no queue and no latency, which flatters the result.
"""
from __future__ import annotations

import csv
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

OUT = Path("data/research/polymarket_lag.csv")
GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"
BIN = "https://data-api.binance.vision/api/v3"
FIELDS = ["ts", "slug", "t_start", "spot", "up_bid", "up_ask", "up_bid_sz", "up_ask_sz"]


def _get(url: str):
    req = urllib.request.Request(url, headers={"accept": "application/json", "user-agent": "predix-research/1.0"})
    with urllib.request.urlopen(req, timeout=6) as r:
        return json.load(r)


def _up_token(slug: str) -> str | None:
    ev = _get(f"{GAMMA}/events?slug={slug}")
    if not ev:
        return None
    m = ev[0]["markets"][0]
    names, toks = json.loads(m["outcomes"]), json.loads(m["clobTokenIds"])
    return toks[names.index("Up")]


def collect(minutes: float) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    new = not OUT.exists()
    end, tokens = time.time() + minutes * 60, {}
    with OUT.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(FIELDS)
        while time.time() < end:
            t0 = time.time()
            start = int(t0) // 300 * 300
            slug = f"btc-updown-5m-{start}"
            try:
                if slug not in tokens:
                    tokens[slug] = _up_token(slug)
                tok = tokens[slug]
                if tok:
                    bt = _get(f"{BIN}/ticker/bookTicker?symbol=BTCUSDT")
                    spot = (float(bt["bidPrice"]) + float(bt["askPrice"])) / 2
                    book = _get(f"{CLOB}/book?token_id={tok}")
                    bids = sorted(((float(x["price"]), float(x["size"])) for x in book["bids"]), reverse=True)
                    asks = sorted((float(x["price"]), float(x["size"])) for x in book["asks"])
                    if bids and asks:
                        w.writerow([f"{time.time():.2f}", slug, start, f"{spot:.2f}", bids[0][0], asks[0][0],
                                    bids[0][1], asks[0][1]])
                        f.flush()
            except Exception as e:  # noqa: BLE001 - a dropped sample is just a gap
                print("skip", type(e).__name__, flush=True)
            time.sleep(max(0.0, 1.0 - (time.time() - t0)))


def _phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def analyze(edge_min: float = 0.06) -> dict:
    import numpy as np
    import pandas as pd

    df = pd.read_csv(OUT)
    df["mid"] = (df.up_bid + df.up_ask) / 2
    df["r"] = np.log(df.spot).diff()
    dt = df.ts.diff().clip(lower=0.2)
    same = df.slug == df.slug.shift()                              # never difference across two windows
    sig = float(np.sqrt((df.r[same] ** 2).sum() / dt[same].sum()))  # realised per-second volatility
    rows, trades, lags = [], [], {}
    for slug, g in df.groupby("slug"):
        g = g.reset_index(drop=True)
        if len(g) < 30 or g.ts.iloc[0] - g.t_start.iloc[0] > 20:    # must see the window open to know S0
            continue
        s0, t_end = g.spot.iloc[0], g.t_start.iloc[0] + 300
        tau = (t_end - g.ts).clip(lower=1)
        g["fair"] = [_phi(math.log(s / s0) / (sig * math.sqrt(t))) for s, t in zip(g.spot, tau)]
        up = g.spot.iloc[-1] >= s0                                  # Binance stand-in for the Chainlink result
        rows.append(g.assign(up=up))
        # one paper trade per window: the first time fair value beats the quote by edge_min, held to the end
        live = g[tau > 20]
        buy_up = live[live.fair - live.up_ask >= edge_min]
        buy_dn = live[(1 - live.fair) - (1 - live.up_bid) >= edge_min]
        first = min([x.index[0] for x in (buy_up, buy_dn) if len(x)], default=None)
        if first is not None:
            side_up = len(buy_up) and buy_up.index[0] == first
            cost = g.up_ask[first] if side_up else 1 - g.up_bid[first]
            won = up if side_up else not up
            trades.append(dict(slug=slug, side="up" if side_up else "down", cost=float(cost), won=bool(won),
                               pnl=float((1 if won else 0) - cost)))
    if not rows:
        return dict(windows=0)
    al = pd.concat(rows)
    # lag: correlation between a change in fair value now and the change in Polymarket's mid k samples later
    # (a sample is however long one loop of collect() took, a few seconds through a proxy, not one second)
    for k in (0, 1, 2, 3, 5, 8, 12, 20):
        xs, ys = [], []
        for _, g in al.groupby("slug"):
            a = g.fair.diff(3).to_numpy()
            b = g.mid.diff(3).shift(-k).to_numpy()
            ok = ~(np.isnan(a) | np.isnan(b))
            xs += list(a[ok]); ys += list(b[ok])
        lags[k] = round(float(np.corrcoef(xs, ys)[0, 1]), 3) if len(xs) > 30 and np.std(xs) > 0 and np.std(ys) > 0 else None
    n = len(trades)
    wins = sum(t["won"] for t in trades)
    res = dict(windows=int(al.slug.nunique()), samples=int(len(al)), sigma_per_s=sig,
               median_spread=float((al.up_ask - al.up_bid).median()),
               mean_abs_gap=float((al.fair - al.mid).abs().mean()), lag_corr=lags,
               edge_min=edge_min, trades=n, wins=int(wins), pnl_per_share=round(sum(t["pnl"] for t in trades), 3),
               avg_cost=round(sum(t["cost"] for t in trades) / n, 3) if n else None)
    return res


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "analyze"
    if cmd == "collect":
        collect(float(sys.argv[2]) if len(sys.argv) > 2 else 60)
    else:
        print(json.dumps(analyze(), indent=1))
