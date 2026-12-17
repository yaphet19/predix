"""Pattern memory: conditions are cut on discovery data only, and a score is just the patterns that match."""
import numpy as np
import pandas as pd

from predix import memory
from predix.features import memecoin as F


def _frame(n=400, seed=0):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({f: rng.normal(size=n) for f in F.FEATURES})


def test_conditions_use_given_edges_not_the_rows_being_scored():
    x = _frame()
    edges = memory._edges(x)
    shifted = x + 100                                   # every value is now "high" by the discovery cut points
    B, names = memory.conditions(shifted, edges)
    hi = [i for i, n in enumerate(names) if n.endswith(":high")]
    lo = [i for i, n in enumerate(names) if n.endswith(":low")]
    assert B[:, hi].all() and not B[:, lo].any()


def test_score_adds_up_only_matching_patterns_and_signs_them():
    x = _frame()
    edges = memory._edges(x)
    f, g = list(edges)[:2]
    pats = [dict(pattern=f"{f}:high", direction="up", lift_discovery=0.10, lift_confirm=0.06),
            dict(pattern=f"{f}:high & {g}:low", direction="down", lift_discovery=-0.20, lift_confirm=-0.30)]
    s = memory.score(x, pats, edges)
    a, b = x[f] >= edges[f][1], x[g] <= edges[g][0]
    assert np.allclose(s[a & ~b], 0.06) and np.allclose(s[a & b], 0.06 - 0.20) and np.allclose(s[~a], 0.0)


def _long_case():
    """Three tokens seen at 10:30: one that survives, one that rugs and stops trading, one whose candles are the
    pool's other side (prices a million times off)."""
    t0 = pd.Timestamp("2026-10-01 10:30")
    x = pd.DataFrame({"chain": "solana", "address": ["ok", "rug", "flip"], "collected_at": t0,
                      "price_usd": [1.0, 1.0, 1.0], "tradeable": True, **{f: 0.0 for f in F.FEATURES}})
    h = int(pd.Timestamp("2026-10-01 10:00").timestamp())
    rows = []
    for k in range(48):                                  # "ok" trades every hour and ends up 50%
        rows.append(("ok", h + k * 3600, 1.5 if k >= 20 else 1.0))
    rows += [("rug", h, 1.0), ("rug", h + 3600, 0.01)]   # collapses in the next hour, then nobody trades
    rows += [("flip", h + k * 3600, 1e6) for k in range(48)]
    c = pd.DataFrame(rows, columns=["address", "t", "close"]).assign(chain="solana")
    c["high"], c["low"] = c.close, c.close
    return x, c


def test_long_dataset_enters_at_the_recorded_price_and_keeps_rugs():
    x, c = _long_case()
    d, info = memory.long_dataset(24, c, pd.Timestamp("2026-12-01"), x)
    got = d.set_index("address").ret
    fee = 2 * memory.FEE_PCT / 100
    assert np.isclose(got["ok"], 0.5 - fee)              # exit is the last close that ended by the horizon
    assert np.isclose(got["rug"], 0.01 - 1 - fee)        # a token that stopped trading keeps its collapse price
    assert "flip" not in got and info["price_mismatch"] == 1


def test_long_dataset_drops_decisions_whose_outcome_is_not_known_yet():
    x, c = _long_case()
    d, info = memory.long_dataset(24, c, pd.Timestamp("2026-10-02 10:00"), x)
    assert d.empty and info["outcome_after_cutoff"] == 3
