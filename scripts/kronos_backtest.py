"""Measure Kronos (github.com/shiyu-coder/Kronos, MIT) before any of its forecasts are shown as a prediction.

Kronos is the open-source candlestick model behind the "forecasts the next 24 candles" dashboards. This runs it
the way those dashboards do (hourly candles, 24 ahead, many sampled paths), walking forward over recent history,
and scores it against the dullest possible baselines.

Run with an environment that has torch and the Kronos repo on the path; neither is a project dependency:

  python scripts/kronos_backtest.py <path-to-Kronos-repo> [out.json] [origins-per-series] [paths] [memecoins]

Majors are scored on hourly candles, 24 hours ahead. Memecoins are scored on 15-minute pool candles, 24 candles
(6 hours) ahead, because trending pools are too young to have enough hourly history.

No lookahead: each forecast sees only candles that closed before its origin. Origins are 24 candles apart so the
scored horizons do not overlap. Series move together, so the counts are not independent.

Memecoin caveat, and it is a big one: the pools are whatever is trending right now. A pool is trending because
it has already gone up, so this sample is tilted towards winners and says nothing about tokens that died.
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
GECKO = "https://api.geckoterminal.com/api/v2/networks/solana"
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


def _gecko(url: str):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={"accept": "application/json", "user-agent": "predix-research/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001 - the free tier answers 429 readily
            time.sleep(10 * (i + 1))
    return None


def meme_series(want: int, need: int) -> list:
    """15-minute candles for the most liquid trending Solana pools that have at least `need` of them."""
    tr = _gecko(f"{GECKO}/trending_pools?page=1&include=base_token") or {}
    names = {t["id"]: t["attributes"].get("symbol") for t in tr.get("included", [])}
    pools = sorted(tr.get("data", []), key=lambda p: -float(p["attributes"].get("reserve_in_usd") or 0))
    out, seen = [], set()
    for p in pools:
        tid = p["relationships"]["base_token"]["data"]["id"]
        if tid in seen or len(out) >= want:
            continue
        seen.add(tid)
        time.sleep(3)
        o = _gecko(f"{GECKO}/pools/{p['attributes']['address']}/ohlcv/minute?aggregate=15&limit=1000")
        rows = (o or {}).get("data", {}).get("attributes", {}).get("ohlcv_list", [])[::-1][:-1]
        if len(rows) < need:
            continue
        df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume"]).astype(float)
        df["t"] *= 1000
        df["amount"] = df.volume                      # pool volume is already in dollars
        df["timestamps"] = pd.to_datetime(df.t, unit="ms")
        out.append((str(names.get(tid) or "?")[:12], "meme", df.reset_index(drop=True), "15min"))
    return out


def summarise(recs: list) -> dict:
    d = pd.DataFrame(recs)
    up, call = d.actual > d.last, d.med > d.last
    return dict(
        n=len(d), series=int(d.sym.nunique()), direction_hit=float((call == up).mean()), always_up_hit=float(up.mean()),
        mae_kronos=float((np.log(d.med / d.actual)).abs().mean()), mae_no_change=float((np.log(d.last / d.actual)).abs().mean()),
        cover_kronos=float(((d.actual >= d.p10) & (d.actual <= d.p90)).mean()),
        cover_vol_cone=float(((d.actual >= d.rw_lo) & (d.actual <= d.rw_hi)).mean()),
        width_kronos=float(np.log(d.p90 / d.p10).mean()), width_vol_cone=float(np.log(d.rw_hi / d.rw_lo).mean()),
        span=[int(d.t.min()), int(d.t.max())])


def main() -> None:
    repo = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "kronos_backtest.json"
    n_orig = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    paths = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    n_meme = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    sys.path.insert(0, repo)
    from model import Kronos, KronosPredictor, KronosTokenizer

    tok = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
    model = Kronos.from_pretrained("NeoQuasar/Kronos-small")
    pred = KronosPredictor(model, tok, device="cpu", max_context=512)
    cols = ["open", "high", "low", "close", "volume", "amount"]

    def sample(df: pd.DataFrame, i: int, freq: str) -> np.ndarray:
        """`paths` sampled closes for the 24 candles after candle i-1. One path per series, so paths stay separate."""
        x = df.loc[i - CTX:i - 1, cols].reset_index(drop=True)
        xt = df.loc[i - CTX:i - 1, "timestamps"].reset_index(drop=True)
        yt = pd.Series(pd.date_range(xt.iloc[-1] + pd.Timedelta(freq), periods=H, freq=freq))
        got = pred.predict_batch([x] * paths, [xt] * paths, [yt] * paths, pred_len=H, T=1.0, top_p=0.9,
                                 sample_count=1, verbose=False)
        return np.array([g["close"].to_numpy() for g in got])

    need = CTX + H * n_orig
    series = [(s, "major", klines(s, need + 50), "1h") for s in SYMS] + meme_series(n_meme, need)
    print("series", [(s[0], s[1], len(s[2])) for s in series], flush=True)
    recs, t0 = [], time.time()

    def save() -> None:
        res = dict(model="Kronos-small", paths=paths, horizon=H, made=int(time.time() * 1000), records=recs)
        for kind in ("major", "meme"):
            part = [r for r in recs if r["kind"] == kind]
            if part:
                res[kind] = summarise(part)
        json.dump(res, open(out, "w"))
        print("PARTIAL", json.dumps({k: res[k] for k in ("major", "meme") if k in res}), flush=True)

    # round-robin over series, newest origin first, so a run cut short is still balanced across series
    for j in range(n_orig):
        for sym, kind, df, freq in series:
            n = len(df)
            i = n - H * (j + 1)                                   # origin: forecast candles i .. i+23
            last = df.close[i - 1]
            allp = sample(df, i, freq)
            fin = allp[:, -1]
            # harness check: the repo's own documented call (one series, paths averaged inside the model code)
            x0 = df.loc[i - CTX:i - 1, cols].reset_index(drop=True)
            xt0 = df.loc[i - CTX:i - 1, "timestamps"].reset_index(drop=True)
            yt0 = pd.Series(pd.date_range(xt0.iloc[-1] + pd.Timedelta(freq), periods=H, freq=freq))
            off = pred.predict(df=x0, x_timestamp=xt0, y_timestamp=yt0, pred_len=H, T=1.0, top_p=0.9,
                               sample_count=5, verbose=False)["close"].to_numpy()
            r = np.log(df.close[i - CTX:i].to_numpy())
            sig = float(np.std(np.diff(r)[-168:]))                # recent per-candle volatility, for the baseline
            band = 1.2816 * sig * math.sqrt(H)
            recs.append(dict(sym=sym, kind=kind, t=int(df.t[i]), last=float(last), actual=float(df.close[i + H - 1]),
                             med=float(np.median(fin)), p10=float(np.quantile(fin, .1)), p90=float(np.quantile(fin, .9)),
                             rw_lo=float(last * math.exp(-band)), rw_hi=float(last * math.exp(band)),
                             step1=float(np.median(allp[:, 0]) / last - 1), step1_official=float(off[0] / last - 1),
                             end_official=float(off[-1] / last - 1), end_mine=float(np.median(fin) / last - 1),
                             end_actual=float(df.close[i + H - 1] / last - 1),
                             ctx_mean_vs_last=float(df.close[i - CTX:i].mean() / last - 1)))
            print("DIAG", json.dumps({k: round(v, 4) for k, v in recs[-1].items() if k.startswith(("step1", "end_", "ctx_"))}), flush=True)
            print(sym, j, f"{time.time() - t0:.0f}s", flush=True)
        save()


if __name__ == "__main__":
    main()
