"""Backfill hourly candles for tokens Predix itself discovered, so patterns can be tested over weeks, not days.

The token list is Predix's own discovery log, losers included, so the sample is not picked with hindsight. Candles
come from GeckoTerminal's free API (about 30 calls a minute per address): up to 1,000 hourly candles per pool, about
41 days, anchored to start at the hour Predix first saw the token. So each series covers the token's life from
discovery onward, which is what a pattern seen at discovery has to predict.

  python scripts/backfill_ohlcv.py SRC [--max N] [--minutes M] [--shard I --shards K] [--out DIR]

SRC is a DuckDB file or the collector's token_snapshots.parquet. Read-only against a public API. Output in DIR
(default data/research): ohlcv_1h[_shardI].parquet, one row per pool per hour, and ohlcv_1h_missing[_shardI].txt,
pools the API returned nothing for, because "vanished" is a result too. Re-running skips pools already done in DIR.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

import duckdb
import pandas as pd

GECKO = "https://api.geckoterminal.com/api/v2/networks"
NETWORK = {"solana": "solana", "base": "base", "ethereum": "eth"}
HOURS = 1000


def tokens(src: str) -> pd.DataFrame:
    """One pool per token (the pool seen most often), with the first time Predix saw it. Random order, fixed seed."""
    if src.endswith(".parquet"):
        con, table = duckdb.connect(), f"read_parquet('{src}')"
    else:
        con, table = duckdb.connect(src, read_only=True), "token_snapshots"
    chains = ", ".join(f"'{c}'" for c in NETWORK)
    toks = con.execute(f"""SELECT chain, address, arg_max(pair, n) AS pair, min(first) AS first_seen FROM (
            SELECT chain, address, pair, count(*) n, min(collected_at) first FROM {table}
            WHERE chain IN ({chains}) AND pair IS NOT NULL GROUP BY 1, 2, 3) GROUP BY 1, 2""").df()
    return toks.sort_values(["chain", "address"]).sample(frac=1, random_state=0).reset_index(drop=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--max", type=int, default=100_000)
    ap.add_argument("--minutes", type=float, default=100)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    ap.add_argument("--out", default="data/research")
    a = ap.parse_args()

    toks = tokens(a.src)
    toks = toks[toks.index % a.shards == a.shard]
    sfx = f"_shard{a.shard}" if a.shards > 1 else ""
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    out, miss = out_dir / f"ohlcv_1h{sfx}.parquet", out_dir / f"ohlcv_1h_missing{sfx}.txt"

    done: set[str] = set()                    # skip anything finished in this or an earlier run (any shard)
    for p in out_dir.glob("ohlcv_1h*.parquet"):
        done |= set(pd.read_parquet(p, columns=["address"]).address.unique())
    for p in out_dir.glob("ohlcv_1h_missing*.txt"):
        done |= set(p.read_text().split())
    have = pd.read_parquet(out) if out.exists() else pd.DataFrame()
    todo = toks[~toks.address.isin(done)]
    print(f"shard {a.shard}/{a.shards}: {len(toks)} tokens, {len(toks) - len(todo)} already done, {len(todo)} to go",
          flush=True)

    parts, end, n, got, wait, limited = [have] if len(have) else [], time.time() + a.minutes * 60, 0, 0, 2.1, 0
    now = int(time.time())
    for r in todo.itertuples():
        if n >= a.max or time.time() > end:
            break
        anchor = min(now, int(pd.Timestamp(r.first_seen).timestamp()) + HOURS * 3600)
        url = (f"{GECKO}/{NETWORK[r.chain]}/pools/{r.pair}/ohlcv/hour"
               f"?aggregate=1&limit={HOURS}&before_timestamp={anchor}")
        rows = None
        for _ in range(6):                    # a 429 means "slow down", so wait and ask again for the same pool
            try:
                req = urllib.request.Request(url, headers={"accept": "application/json",
                                                           "user-agent": "predix-research/1.0"})
                with urllib.request.urlopen(req, timeout=20) as f:
                    rows = json.load(f)["data"]["attributes"]["ohlcv_list"]
                wait = max(2.1, wait * 0.9)
                break
            except urllib.error.HTTPError as e:
                if e.code != 429:
                    rows = []                 # 404 and friends: the API does not know this pool
                    break
                limited += 1
                wait = min(60, wait * 2)
                time.sleep(wait)
            except Exception:  # noqa: BLE001  network hiccup: pause, try again
                time.sleep(5)
        if rows is None:
            continue                          # still refused after retries; left undone for the next run
        n += 1
        if rows:
            got += 1
            d = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume"])
            d["chain"], d["address"], d["pair"], d["first_seen"] = r.chain, r.address, r.pair, r.first_seen
            parts.append(d)
        else:
            with miss.open("a") as f:
                f.write(r.address + "\n")
        if n % 100 == 0:
            pd.concat(parts).to_parquet(out)
            print(f"{n} pools ({got} with candles), {sum(len(p) for p in parts)} candles, "
                  f"{limited} rate-limit waits, pause now {wait:.1f}s", flush=True)
        time.sleep(wait)
    if parts:
        pd.concat(parts).to_parquet(out)
    print(f"done: {n} pools this run ({got} with candles), {len(todo) - n} left in this shard", flush=True)


if __name__ == "__main__":
    main()
