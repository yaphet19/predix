"""Measure Kronos (github.com/shiyu-coder/Kronos, MIT) before any of its forecasts are shown as a prediction.

Kronos is the open-source candlestick model behind the "forecasts the next 24 candles" dashboards. This runs it
the way those dashboards do (hourly candles, 24 ahead, many sampled paths), walking forward over recent history,
and scores it against the dullest possible baselines.

Run with an environment that has torch and the Kronos repo on the path; neither is a project dependency:

  python scripts/kronos_backtest.py <path-to-Kronos-repo> [out.json] [origins-per-symbol] [paths]

No lookahead: each forecast sees only candles that closed before its origin. Origins are 24 hours apart so the
scored horizons do not overlap. The three symbols move together, so the counts are not independent.
"""
from __future__ import annotations

import json
import math
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

BIN = "https://data-api.binance.vision/api/v3"
SYMS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
H, CTX = 24, 400


def klines(sym: str, n: int) -> pd.DataFrame:
    rows, end = [], None
    while len(rows) < n:
        url = f"{BIN}/klines?symbol={sym}&interval=1h&limit=1000" + (f"&endTime={end}" if end else "")
        with urllib.request.urlopen(url, timeout=20) as r:
            part = json.load(r)
        if not part:
            break
        rows = part + rows
        end = part[0][0] - 1
    df = pd.DataFrame(rows, columns="t o h l c v ct q n tb tq x".split())[["t", "o", "h", "l", "c", "v", "q"]].astype(float)
    df = df.iloc[:-1]                      # drop the candle still forming
    df.columns = ["t", "open", "high", "low", "close", "volume", "amount"]
    df["timestamps"] = pd.to_datetime(df.t, unit="ms")
    return df.tail(n).reset_index(drop=True)


def main() -> None:
    repo = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "kronos_backtest.json"
    n_orig = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    paths = int(sys.argv[4]) if len(sys.argv) > 4 else 30
    sys.path.insert(0, repo)
    from model import Kronos, KronosPredictor, KronosTokenizer

    tok = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
    model = Kronos.from_pretrained("NeoQuasar/Kronos-small")
    pred = KronosPredictor(model, tok, device="cpu", max_context=512)
    cols = ["open", "high", "low", "close", "volume", "amount"]

    def sample(df: pd.DataFrame, i: int) -> np.ndarray:
        """`paths` sampled closes for the 24 hours after candle i-1. One path per series, so paths stay separate."""
        x = df.loc[i - CTX:i - 1, cols].reset_index(drop=True)
        xt = df.loc[i - CTX:i - 1, "timestamps"].reset_index(drop=True)
        yt = pd.Series(pd.date_range(xt.iloc[-1] + pd.Timedelta(hours=1), periods=H, freq="1h"))
        got = pred.predict_batch([x] * paths, [xt] * paths, [yt] * paths, pred_len=H, T=1.0, top_p=0.9,
                                 sample_count=1, verbose=False)
        return np.array([g["close"].to_numpy() for g in got])

    recs, latest, t0 = [], {}, time.time()
    for sym in SYMS:
        df = klines(sym, CTX + H * (n_orig + 1) + 200)
        n = len(df)
        for j in range(n_orig):
            i = n - H * (j + 1)                                   # origin: forecast candles i .. i+23
            last = df.close[i - 1]
            p = sample(df, i)
            fin = p[:, -1]
            actual = df.close[i + H - 1]
            r = np.log(df.close[i - CTX:i].to_numpy())
            sig = float(np.std(np.diff(r)[-168:]))                # last week's hourly volatility, for the baseline
            band = 1.2816 * sig * math.sqrt(H)
            recs.append(dict(sym=sym, t=int(df.t[i]), last=float(last), actual=float(actual),
                             med=float(np.median(fin)), p10=float(np.quantile(fin, .1)), p90=float(np.quantile(fin, .9)),
                             up_frac=float((fin > last).mean()), rw_lo=float(last * math.exp(-band)),
                             rw_hi=float(last * math.exp(band))))
            print(sym, j, f"{time.time() - t0:.0f}s", flush=True)
        p = sample(df, n)                                          # the live forecast, from the latest closed candle
        latest[sym] = dict(t=int(df.t[n - 1]) + 3_600_000, last=float(df.close[n - 1]),
                           med=[float(x) for x in np.median(p, 0)], p10=[float(x) for x in np.quantile(p, .1, 0)],
                           p90=[float(x) for x in np.quantile(p, .9, 0)], up_frac=float((p[:, -1] > df.close[n - 1]).mean()))

    d = pd.DataFrame(recs)
    up = d.actual > d.last
    call = d.med > d.last
    summary = dict(
        n=len(d), per_symbol=n_orig, paths=paths, horizon_h=H, model="Kronos-small",
        direction_hit=float((call == up).mean()), always_up_hit=float(up.mean()),
        mae_kronos=float((np.log(d.med / d.actual)).abs().mean()), mae_no_change=float((np.log(d.last / d.actual)).abs().mean()),
        cover_kronos=float(((d.actual >= d.p10) & (d.actual <= d.p90)).mean()),
        cover_vol_cone=float(((d.actual >= d.rw_lo) & (d.actual <= d.rw_hi)).mean()),
        width_kronos=float(np.log(d.p90 / d.p10).mean()), width_vol_cone=float(np.log(d.rw_hi / d.rw_lo).mean()),
        span=[int(d.t.min()), int(d.t.max())], made=int(time.time() * 1000),
    )
    json.dump(dict(summary=summary, latest=latest, records=recs), open(out, "w"))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
