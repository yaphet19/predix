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
