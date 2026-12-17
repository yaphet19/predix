"""Can Kronos pick memecoins that are about to win, judged before they have won?

The fair test uses tokens as they looked when Predix first saw them, losers included, not today's trending list.
Predix recorded 26,000 Solana tokens every five minutes for five days in September, rugs and all. This script
replays that record:

  for each token, stand at 8 hours after it was first seen, show Kronos only the candles up to that moment,
  ask for the next 3 hours, and compare with what actually happened.

One decision per token, so a token cannot be counted twice. Settings were fixed before the run and it is run
once: 15-minute candles, 32 candles of context, 12 candles ahead, liquidity of at least $10,000 at the decision.

  python scripts/kronos_memecoins.py <path-to-Kronos-repo> [out.json] [tokens] [paths]

What it cannot see: a token the collector stopped tracking inside those 11 hours, or missed for more
than a fifth of them, is left out, and the count of
those is reported. Fees, slippage and the cost of getting out of a thin pool are ignored, which flatters any
"top picks" return. Medians are reported, never means: dust prices make means meaningless here.
"""
from __future__ import annotations

import json
import math
import sys
import time

import numpy as np
import pandas as pd

SEED = "data/seed/token_snapshots.parquet"
CTX, H, BAR = 32, 12, "15min"
MIN_LIQ = 10_000.0


def candles() -> tuple[list, dict]:
    """One (address, frame) per eligible token: CTX candles before the decision and H after, nothing else."""
    df = pd.read_parquet(SEED, columns=["address", "pair", "collected_at", "price_usd", "liquidity_usd", "vol_1h"])
    df = df[df.price_usd > 0]
    start = df.collected_at.min()
    # one pool per token: the one seen most often
    top = df.groupby(["address", "pair"]).size().reset_index(name="n").sort_values("n").drop_duplicates("address", keep="last")
    df = df.merge(top[["address", "pair"]], on=["address", "pair"])
    first = df.groupby("address").collected_at.transform("min")
    df = df[first > start + pd.Timedelta(hours=2)]              # seen arriving, not already there at switch-on
    first = first[df.index]
    df["bar"] = ((df.collected_at - first) / pd.Timedelta(BAR)).astype(int)
    seen = df.address.nunique()
    last_bar = df.groupby("address").bar.max()
    df = df[df.bar < CTX + H]
    g = df.sort_values("collected_at").groupby(["address", "bar"])
    c = g.agg(open=("price_usd", "first"), high=("price_usd", "max"), low=("price_usd", "min"), close=("price_usd", "last"),
              volume=("vol_1h", "last"), liq=("liquidity_usd", "last"), t=("collected_at", "first")).reset_index()
    c["volume"] = c.volume.fillna(0) / 4                         # an hour's dollar volume spread over four bars
    out, short, thin = [], 0, 0
    for addr, f in c.groupby("address"):
        # still being tracked at the end of the horizon, and at least 80% of the bars actually observed
        if last_bar[addr] < CTX + H - 1 or len(f) < 0.8 * (CTX + H):
            short += 1
            continue
        t0 = f.t.iloc[0]
        f = f.set_index("bar").reindex(range(CTX + H))
        f["close"] = f.close.ffill()                              # a missed sample is a flat bar with no volume
        for col in ("open", "high", "low"):
            f[col] = f[col].fillna(f.close)
        f["volume"] = f.volume.fillna(0)
        f["liq"] = f.liq.ffill()
        f["t"] = [t0 + pd.Timedelta(BAR) * i for i in range(CTX + H)]
        f["amount"] = f.volume
        if not (f.liq.iloc[CTX - 1] >= MIN_LIQ):
            thin += 1
            continue
        out.append((addr, f.reset_index()))
    return out, dict(tokens_seen=int(seen), dropped_untracked=short, dropped_thin=thin, eligible=len(out))


def auc(score: np.ndarray, y: np.ndarray) -> float | None:
    pos, neg = score[y], score[~y]
    if not len(pos) or not len(neg):
        return None
    r = pd.Series(np.concatenate([pos, neg])).rank().to_numpy()
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def summarise(d: pd.DataFrame) -> dict:
    up, win, crash = (d.ret > 0).to_numpy(), (d.ret >= .25).to_numpy(), (d.ret <= -.5).to_numpy()
    res = dict(n=len(d), base_up=float(up.mean()), base_win25=float(win.mean()), base_crash50=float(crash.mean()),
               median_ret_all=float(d.ret.median()))
    for name, col in (("kronos", "k_med"), ("kronos_upfrac", "k_up"), ("momentum_1h", "mom")):
        s = d[col].to_numpy()
        res[f"auc_up_{name}"] = auc(s, up)
        res[f"auc_win25_{name}"] = auc(s, win)
    k = max(1, len(d) // 10)
    for name, col in (("kronos", "k_med"), ("momentum_1h", "mom")):
        top = d.nlargest(k, col)
        res[f"top10pct_{name}"] = dict(n=len(top), median_ret=float(top.ret.median()), up=float((top.ret > 0).mean()),
                                       win25=float((top.ret >= .25).mean()), crash50=float((top.ret <= -.5).mean()))
    return res


def main() -> None:
    repo = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "kronos_memecoins.json"
    n_tok = int(sys.argv[3]) if len(sys.argv) > 3 else 600
    paths = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    toks, counts = candles()
    rng = np.random.default_rng(0)
    pick = sorted(rng.choice(len(toks), size=min(n_tok, len(toks)), replace=False))
    toks = [toks[i] for i in pick]
    print("counts", counts, "scoring", len(toks), flush=True)

    sys.path.insert(0, repo)
    from model import Kronos, KronosPredictor, KronosTokenizer
    pred = KronosPredictor(Kronos.from_pretrained("NeoQuasar/Kronos-small"),
                           KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base"), device="cpu", max_context=512)
    cols = ["open", "high", "low", "close", "volume", "amount"]
    recs, t0, B = [], time.time(), 16
    for b in range(0, len(toks), B):
        xs, xts, yts, meta = [], [], [], []
        for addr, f in toks[b:b + B]:
            x = f.loc[:CTX - 1, cols].reset_index(drop=True)
            xt = pd.Series(pd.date_range(f.t[0].floor(BAR), periods=CTX, freq=BAR))
            yt = pd.Series(pd.date_range(xt.iloc[-1] + pd.Timedelta(BAR), periods=H, freq=BAR))
            last, actual = float(f.close[CTX - 1]), float(f.close[CTX + H - 1])
            meta.append((addr, last, actual, float(f.close[CTX - 1] / f.close[CTX - 5] - 1), int(f.t[CTX - 1].timestamp())))
            xs += [x] * paths
            xts += [xt] * paths
            yts += [yt] * paths
        got = pred.predict_batch(xs, xts, yts, pred_len=H, T=1.0, top_p=0.9, sample_count=1, verbose=False)
        for i, (addr, last, actual, mom, ts) in enumerate(meta):
            fin = np.array([g["close"].iloc[-1] for g in got[i * paths:(i + 1) * paths]])
            recs.append(dict(addr=addr, t=ts, ret=actual / last - 1, k_med=float(np.median(fin) / last - 1),
                             k_up=float((fin > last).mean()), mom=mom))
        res = dict(model="Kronos-small", ctx=CTX, horizon_bars=H, bar=BAR, paths=paths, counts=counts,
                   made=int(time.time() * 1000), summary=summarise(pd.DataFrame(recs)), records=recs)
        json.dump(res, open(out, "w"))
        print(f"{len(recs)}/{len(toks)} {time.time() - t0:.0f}s PARTIAL", json.dumps(res["summary"]), flush=True)


if __name__ == "__main__":
    main()
