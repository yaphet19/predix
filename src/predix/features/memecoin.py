"""Point-in-time memecoin features from 5-minute snapshots.

`build(as_of)` uses only rows collected at or before `as_of`, so appending later rows cannot change an earlier
answer. That property is enforced by `tests/test_leakage.py`, not just intended.

Shape of the problem, and why the features look like this. A token is observed every 5 minutes from the moment it
first appears in a discovery feed. The question asked at each observation is "over the next few hours, does this rise
X% before it falls Y%". So every feature has to be computable from the token's own short history plus a safety
verdict, and none of it may reach forward.

One deliberate omission: no feature encodes *which* token this is. Symbol, name and address are excluded so the model
cannot memorise individual winners from the training window and replay them.
"""
from __future__ import annotations

from datetime import datetime

import numpy as np
import pandas as pd

from ..core import db

# Grouped by what they measure, because the groups are what the results get read by.
PRICE = ["r_5m", "r_15m", "r_1h", "r_6h", "vol_1h", "drawdown_from_high", "run_up_from_low"]
FLOW = ["buy_sell_1h", "buy_sell_24h", "txns_1h", "txns_per_min", "vol_usd_1h", "turnover_1h"]
LIQUIDITY = ["liq_usd", "log_liq", "liq_chg_1h", "liq_chg_15m", "fdv_over_liq", "round_trip_cost"]
AGE = ["age_h", "snapshots_seen", "log_age_h"]
SAFETY = ["safety_score", "safety_pass", "top10_pct", "top1_pct", "lp_locked_pct", "lp_bonding_curve_pct", "is_boosted"]
# Retired 21 Sep after a pre-registered re-test. Holder features score exactly chance on their own - 0.491,
# 0.494, 0.505, 0.505 across four measurements on two different frames and two random seeds - and dropping them
# moves the model by -0.001 and +0.003, which is nothing. They are ~85% missing (collection began 17 Sep, Solana
# only), so this says the coverage is too thin to carry information, not that holder concentration is
# uninformative in principle. The columns are still COLLECTED and still built below; they are simply not fed to
# the model. Put them back in FEATURES if coverage ever improves, and re-run scripts/feature_ablation.py twice
# before believing any difference it shows.
HOLDERS = ["h_top1", "h_top10", "h_pool_pct", "h_wallets_gt_1pct", "h_top10_chg_1h"]
FEATURES = PRICE + FLOW + LIQUIDITY + AGE + SAFETY

# The book will not enter a pool thinner than this, so it decides which rows are eligible *entries* — and nothing
# else. It is deliberately NOT a filter on the price history.
#
# Applying it as a row filter (which this module did until it was measured) deletes exactly the observations that
# matter. Half of all tokens that ever cross the floor end their life below it, and their median price move after
# the last above-floor sample is -92%. Filter those rows away and every rug's collapse vanishes from the series a
# barrier window is watching, so the worst outcomes become unlabelable and the model is scored only on survivors.
# Features and labels therefore run over the full price path; `tradeable` marks the rows the book could act on.
MIN_LIQ_USD = 10_000.0


def snapshots(as_of: datetime | None = None, min_liq: float = MIN_LIQ_USD) -> pd.DataFrame:
    """Raw 5-minute observations, point-in-time. One row per (token, snapshot), the whole path, survivors or not."""
    where = "WHERE s.collected_at <= ?" if as_of else "WHERE TRUE"
    params: list = [as_of] if as_of else []
    return db.query(f"""
        SELECT s.chain, s.address, s.collected_at, s.price_usd, s.liquidity_usd, s.fdv,
               s.vol_1h, s.vol_24h, s.buys_1h, s.sells_1h, s.buys_24h, s.sells_24h,
               s.chg_5m, s.chg_1h, s.chg_6h, s.boosted,
               t.first_seen_at, t.pair_created_at,
               s.liquidity_usd >= {min_liq} AS tradeable
        FROM token_snapshots s
        JOIN tokens t USING (chain, address)
        {where} AND s.price_usd > 0
        ORDER BY s.chain, s.address, s.collected_at""", params)


def _safety_at(as_of: datetime | None) -> pd.DataFrame:
    """Latest safety verdict per token as of `as_of`. Joined as-of below so a later re-check never leaks backwards."""
    where = "WHERE checked_at <= ?" if as_of else ""
    params: list = [as_of] if as_of else []
    return db.query(f"""
        SELECT chain, address, checked_at, verdict, score,
               TRY_CAST(json_extract(facts, '$.top10_pct') AS DOUBLE) AS top10_pct,
               TRY_CAST(json_extract(facts, '$.top1_pct') AS DOUBLE) AS top1_pct,
               TRY_CAST(json_extract(facts, '$.lp_locked_pct') AS DOUBLE) AS lp_locked_pct,
               TRY_CAST(json_extract(facts, '$.lp_bonding_curve_pct') AS DOUBLE) AS lp_bonding_curve_pct
        FROM safety_checks {where} ORDER BY chain, address, checked_at""", params)


def _holders_at(as_of: datetime | None) -> pd.DataFrame:
    where = "WHERE collected_at <= ?" if as_of else ""
    params: list = [as_of] if as_of else []
    return db.query(f"""
        SELECT chain, address, collected_at, top1_wallet_pct, top10_wallet_pct, pool_pct, n_wallets_gt_1pct
        FROM holder_snapshots {where} ORDER BY chain, address, collected_at""", params)


def _asof_join(left: pd.DataFrame, right: pd.DataFrame, right_time: str, cols: dict[str, str]) -> pd.DataFrame:
    """Attach the most recent `right` row at or before each left row's time, per token.

    merge_asof is the only join that expresses "what did we know then" without a correlated subquery per row. It
    needs both sides sorted by the time key, hence the sorts; `by` keeps tokens from borrowing each other's rows.
    """
    if right.empty:
        for dst in cols.values():
            left[dst] = np.nan
        return left
    r = right.rename(columns={right_time: "_t", **cols})[["chain", "address", "_t", *cols.values()]]
    out = pd.merge_asof(
        left.sort_values("collected_at"), r.sort_values("_t"),
        left_on="collected_at", right_on="_t", by=["chain", "address"], direction="backward")
    return out.drop(columns=["_t"])


def build(as_of: datetime | None = None, min_liq: float = MIN_LIQ_USD) -> pd.DataFrame:
    """One row per (token, 5-minute observation) with every feature computable at that instant."""
    s = snapshots(as_of, min_liq)
    if s.empty:
        return pd.DataFrame(columns=["chain", "address", "collected_at", "tradeable", *FEATURES])

    s = s.sort_values(["chain", "address", "collected_at"]).reset_index(drop=True)
    g = s.groupby(["chain", "address"], sort=False)

    # --- price -------------------------------------------------------------------------------------------
    # Snapshots are nominally 5 minutes apart, so a lag of k rows is ~5k minutes. Using row lags rather than a
    # time-based window keeps this defined for tokens whose collection had gaps, at the cost of those lags meaning
    # slightly more elapsed time; `snapshots_seen` lets a model learn to discount those rows.
    px = s["price_usd"]
    s["r_5m"] = g["price_usd"].pct_change(1) * 100
    s["r_15m"] = g["price_usd"].pct_change(3) * 100
    s["r_1h"] = g["price_usd"].pct_change(12) * 100
    s["r_6h"] = g["price_usd"].pct_change(72) * 100
    s["vol_1h"] = g["price_usd"].transform(lambda x: x.pct_change().rolling(12, min_periods=4).std() * 100)
    run_high = g["price_usd"].cummax()
    run_low = g["price_usd"].cummin()
    s["drawdown_from_high"] = (px / run_high - 1) * 100
    s["run_up_from_low"] = (px / run_low - 1) * 100

    # --- flow --------------------------------------------------------------------------------------------
    b1, s1 = s["buys_1h"].fillna(0), s["sells_1h"].fillna(0)
    b24, s24 = s["buys_24h"].fillna(0), s["sells_24h"].fillna(0)
    s["buy_sell_1h"] = b1 / (s1 + 1)
    s["buy_sell_24h"] = b24 / (s24 + 1)
    s["txns_1h"] = b1 + s1
    s["vol_usd_1h"] = s["vol_1h_usd"] if "vol_1h_usd" in s else s["vol_1h"].fillna(0)
    s["turnover_1h"] = s["vol_usd_1h"] / s["liquidity_usd"].replace(0, np.nan)

    # --- liquidity ---------------------------------------------------------------------------------------
    liq = s["liquidity_usd"]
    s["liq_usd"] = liq
    s["log_liq"] = np.log10(liq.clip(lower=1))
    s["liq_chg_1h"] = g["liquidity_usd"].pct_change(12) * 100
    s["liq_chg_15m"] = g["liquidity_usd"].pct_change(3) * 100
    s["fdv_over_liq"] = s["fdv"] / liq.replace(0, np.nan)
    # The book's own cost model: a $100 trade against this pool, both sides, plus fee and MEV penalty.
    s["round_trip_cost"] = 2 * (0.25 + 100.0 / (liq / 2 + 100.0) * 100) + 1.0

    # --- age ---------------------------------------------------------------------------------------------
    born = s["pair_created_at"].fillna(s["first_seen_at"])
    # Clipped at zero: a handful of pairs report a creation time a few seconds after our first snapshot of them,
    # which is clock skew between the feed and the chain, not a token observed before it existed.
    s["age_h"] = ((s["collected_at"] - born).dt.total_seconds() / 3600).clip(lower=0.0)
    s["log_age_h"] = np.log10(s["age_h"].clip(lower=0.05))
    s["snapshots_seen"] = g.cumcount() + 1
    s["txns_per_min"] = s["txns_1h"] / 60.0

    # --- safety and holders, joined as-of ------------------------------------------------------------------
    s = _asof_join(s, _safety_at(as_of), "checked_at", {
        "score": "safety_score", "verdict": "_verdict", "top10_pct": "top10_pct", "top1_pct": "top1_pct",
        "lp_locked_pct": "lp_locked_pct", "lp_bonding_curve_pct": "lp_bonding_curve_pct"})
    s["safety_pass"] = (s["_verdict"] == "PASS").astype(float)
    s["is_boosted"] = s["boosted"].fillna(False).astype(float)

    h = _holders_at(as_of)
    s = _asof_join(s, h, "collected_at", {
        "top1_wallet_pct": "h_top1", "top10_wallet_pct": "h_top10",
        "pool_pct": "h_pool_pct", "n_wallets_gt_1pct": "h_wallets_gt_1pct"})
    if not h.empty:
        prev = h.copy()
        prev["collected_at"] = prev["collected_at"] + pd.Timedelta(hours=1)
        s = _asof_join(s, prev, "collected_at", {"top10_wallet_pct": "_h_top10_1h_ago"})
        s["h_top10_chg_1h"] = s["h_top10"] - s["_h_top10_1h_ago"]
        s = s.drop(columns=["_h_top10_1h_ago"])
    else:
        s["h_top10_chg_1h"] = np.nan

    keep = ["chain", "address", "collected_at", "price_usd", "tradeable", *FEATURES]
    return s[[c for c in keep if c in s.columns]].replace([np.inf, -np.inf], np.nan)
