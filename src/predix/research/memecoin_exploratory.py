"""Exploratory research on newly discovered memecoins from our own point-in-time snapshots.
Writes docs/research/02_exploratory_memecoins.md. Every token ever discovered is included (dead ones too).
Outcome windows: 1h, 6h, 24h after first snapshot. "Dead" = liquidity < $1k or price down >80%.
"""
from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pandas as pd

from ..core import db
from ..core.config import ROOT


def build_outcomes() -> pd.DataFrame:
    snaps = db.query("SELECT chain, address, collected_at, price_usd, liquidity_usd, vol_1h, buys_1h, sells_1h, chg_1h, boosted, fdv FROM token_snapshots ORDER BY collected_at")
    toks = db.query("SELECT chain, address, first_seen_at, first_source, pair_created_at FROM tokens")
    safe = db.query("SELECT chain, address, verdict, score FROM safety_checks QUALIFY row_number() OVER (PARTITION BY chain, address ORDER BY checked_at) = 1")
    rows = []
    now = datetime.now(timezone.utc)
    for (c, a), g in snaps.groupby(["chain", "address"]):
        g = g.sort_values("collected_at")
        f = g.iloc[0]
        if f["price_usd"] <= 0:
            continue
        t0 = pd.Timestamp(f["collected_at"], tz="UTC") if pd.Timestamp(f["collected_at"]).tzinfo is None else pd.Timestamp(f["collected_at"])
        r = dict(chain=c, address=a, t0=t0, p0=f["price_usd"], liq0=f["liquidity_usd"], vol1h0=f["vol_1h"], buys0=f["buys_1h"], sells0=f["sells_1h"],
                 bs_ratio0=(f["buys_1h"] + 1) / (f["sells_1h"] + 1), chg1h0=f["chg_1h"], boosted0=bool(f["boosted"]), fdv0=f["fdv"],
                 liq_to_fdv=(f["liquidity_usd"] / f["fdv"]) if f["fdv"] else np.nan, n_snaps=len(g))
        gt = g.assign(t=pd.to_datetime(g["collected_at"], utc=True))
        for h in (1, 6, 24):
            w = gt[gt["t"] <= t0 + pd.Timedelta(hours=h)]
            have = (now - t0) >= pd.Timedelta(hours=h)
            r[f"max_{h}h"] = w["price_usd"].max() / f["price_usd"] - 1 if have else np.nan
            r[f"min_{h}h"] = w["price_usd"].min() / f["price_usd"] - 1 if have else np.nan
            last = w.iloc[-1]
            r[f"ret_{h}h"] = last["price_usd"] / f["price_usd"] - 1 if have else np.nan
            r[f"dead_{h}h"] = (last["liquidity_usd"] < 1000 or last["price_usd"] < 0.2 * f["price_usd"]) if have else np.nan
        rows.append(r)
    df = pd.DataFrame(rows).merge(toks, on=["chain", "address"], how="left").merge(safe, on=["chain", "address"], how="left")
    df["age_h0"] = (df["t0"] - pd.to_datetime(df["pair_created_at"], utc=True)).dt.total_seconds() / 3600
    return df


def _grp(df: pd.DataFrame, col: str, h: int, q: int = 4) -> pd.DataFrame:
    d = df.dropna(subset=[col, f"ret_{h}h"]).copy()
    if d[col].dtype == bool or d[col].nunique() <= 4:
        d["bucket"] = d[col].astype(str)
    else:
        d["bucket"] = pd.qcut(d[col].rank(method="first"), q, labels=[f"Q{i+1}" for i in range(q)])
    g = d.groupby("bucket", observed=True)
    return pd.DataFrame({"n": g.size(), f"median ret {h}h": g[f"ret_{h}h"].median(), f"share +50% within {h}h": g[f"max_{h}h"].apply(lambda s: (s >= 0.5).mean()),
                         f"share -50% within {h}h": g[f"min_{h}h"].apply(lambda s: (s <= -0.5).mean()), f"dead by {h}h": g[f"dead_{h}h"].apply(lambda s: s.astype(float).mean()),
                         f"avg {col}": g[col].mean() if pd.api.types.is_numeric_dtype(d[col]) else g.size() * 0})


def fmt(t: pd.DataFrame) -> str:
    t = t.copy()
    for c in t.columns:
        if any(k in c for k in ("ret", "share", "dead")):
            t[c] = (t[c] * 100).round(1).astype(str) + "%"
        elif t[c].dtype.kind == "f":
            t[c] = t[c].round(3)
    return t.to_markdown()


def main() -> str:
    df = build_outcomes()
    now = datetime.now(timezone.utc)
    L = [f"# Exploratory research: newly discovered memecoins\n", f"_Generated {now:%Y-%m-%d %H:%M} UTC from {len(df)} tokens discovered since {df['t0'].min():%Y-%m-%d %H:%M} UTC "
         f"across {', '.join(sorted(df['chain'].unique()))}. Includes every token discovered, dead or alive (no survivorship filter)._\n",
         "Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; "
         "numbers below are early and will move. Nothing here is a trading rule yet.\n"]
    hs = [h for h in (1, 6, 24) if df[f"ret_{h}h"].notna().sum() >= 30]
    if not hs:
        L.append("**Not enough tokens have aged past 1 hour yet. Re-run after the collector has been running for a day.**")
        text = "\n".join(L); (ROOT / "docs/research/02_exploratory_memecoins.md").write_text(text); return text
    L += ["## 1. What happens to a newly discovered token?\n"]
    rows = []
    for h in hs:
        d = df.dropna(subset=[f"ret_{h}h"])
        rows.append(dict(horizon=f"{h}h", n=len(d), **{"median return": d[f"ret_{h}h"].median(), "mean return": d[f"ret_{h}h"].mean(), "share up": (d[f"ret_{h}h"] > 0).mean(),
                         "share +50% at some point": (d[f"max_{h}h"] >= 0.5).mean(), "share +100% at some point": (d[f"max_{h}h"] >= 1.0).mean(),
                         "share -50% at some point": (d[f"min_{h}h"] <= -0.5).mean(), "dead": d[f"dead_{h}h"].astype(float).mean()}))
    L += [fmt(pd.DataFrame(rows).set_index("horizon")), "", "By chain (longest horizon available):\n"]
    h = hs[-1]
    L += [fmt(df.dropna(subset=[f"ret_{h}h"]).groupby("chain").agg(n=("address", "size"), **{f"median ret {h}h": (f"ret_{h}h", "median"), f"share +50%": (f"max_{h}h", lambda s: (s >= 0.5).mean()),
                                                                     f"share -50%": (f"min_{h}h", lambda s: (s <= -0.5).mean()), "dead": (f"dead_{h}h", lambda s: s.astype(float).mean())})), ""]
    L += [f"## 2. Did the safety verdict at discovery predict the outcome ({h}h)?\n", fmt(_grp(df.assign(verdict=df["verdict"].fillna("unchecked")), "verdict", h)), ""]
    L += [f"## 3. Paid promotion (DexScreener boost) at discovery ({h}h)\n", fmt(_grp(df, "boosted0", h)), ""]
    L += [f"## 4. Liquidity at discovery, quartiles ({h}h)\n", fmt(_grp(df, "liq0", h)), ""]
    L += [f"## 5. Buy/sell pressure in the hour before discovery ({h}h)\n", fmt(_grp(df, "bs_ratio0", h)), ""]
    L += [f"## 6. Token age at discovery, quartiles in hours ({h}h)\n", fmt(_grp(df.dropna(subset=["age_h0"]), "age_h0", h)), ""]
    if df["liq_to_fdv"].notna().sum() >= 30:
        L += [f"## 7. Liquidity / fully-diluted value at discovery ({h}h)\n", "Low = tiny real money behind a big headline market cap.\n", fmt(_grp(df, "liq_to_fdv", h)), ""]
    L += ["## 8. Reading\n", "_Add plain-language interpretation after the first full day of data._\n"]
    text = "\n".join(L)
    (ROOT / "docs/research/02_exploratory_memecoins.md").write_text(text)
    return text


if __name__ == "__main__":
    print(main())
