"""Backfill hourly candles for tokens Predix itself discovered, so patterns can be tested over months, not days.

The token list is Predix's own discovery log, losers included, so the sample is not picked with hindsight. Candles
come from GeckoTerminal's free API (about 30 calls a minute): up to 1,000 hourly candles per pool, roughly 41 days.

  python scripts/backfill_ohlcv.py <duckdb-with-token_snapshots> [max-tokens] [minutes]

Read-only against a public API. Output: data/research/ohlcv_1h.parquet (one row per pool per hour). A pool the API
no longer knows is recorded with zero rows in data/research/ohlcv_1h_missing.txt, because "vanished" is a result.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import duckdb
import pandas as pd

OUT = Path("data/research/ohlcv_1h.parquet")
MISS = Path("data/research/ohlcv_1h_missing.txt")
GECKO = "https://api.geckoterminal.com/api/v2/networks/solana"


def main() -> None:
    src = sys.argv[1]
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 2500
    minutes = float(sys.argv[3]) if len(sys.argv) > 3 else 100
    con = duckdb.connect(src, read_only=True)
    toks = con.execute("""SELECT address, arg_max(pair, n) AS pair, min(first) AS first_seen FROM (
            SELECT address, pair, count(*) n, min(collected_at) first FROM token_snapshots
            WHERE chain = 'solana' AND pair IS NOT NULL GROUP BY 1, 2) GROUP BY 1""").df()
    toks = toks.sample(frac=1, random_state=0).reset_index(drop=True)          # random order, fixed seed
    OUT.parent.mkdir(parents=True, exist_ok=True)
    have = pd.read_parquet(OUT) if OUT.exists() else pd.DataFrame()
    done = set(have.address.unique()) if len(have) else set()
    done |= set(MISS.read_text().split()) if MISS.exists() else set()
    parts, end, n, wait = [have] if len(have) else [], time.time() + minutes * 60, 0, 2.2
    for r in toks.itertuples():
        if n >= cap or time.time() > end:
            break
        if r.address in done:
            continue
        url = f"{GECKO}/pools/{r.pair}/ohlcv/hour?aggregate=1&limit=1000"
        try:
            req = urllib.request.Request(url, headers={"accept": "application/json", "user-agent": "predix-research/1.0"})
            with urllib.request.urlopen(req, timeout=20) as f:
                rows = json.load(f)["data"]["attributes"]["ohlcv_list"]
            wait = max(2.2, wait * 0.9)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = min(60, wait * 2)
                time.sleep(wait)
                continue
            rows = []
        except Exception:  # noqa: BLE001
            time.sleep(5)
            continue
        n += 1
        if rows:
            d = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume"])
            d["address"], d["pair"], d["first_seen"] = r.address, r.pair, r.first_seen
            parts.append(d)
        else:
            with MISS.open("a") as f:
                f.write(r.address + "\n")
        if n % 50 == 0:
            pd.concat(parts).to_parquet(OUT)
            print(n, "pools,", sum(len(p) for p in parts), "candles", flush=True)
        time.sleep(wait)
    if parts:
        pd.concat(parts).to_parquet(OUT)
    print("done", n, flush=True)


if __name__ == "__main__":
    main()
