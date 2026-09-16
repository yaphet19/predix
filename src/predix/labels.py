"""Triple-barrier labels. Entry at the NEXT bar's open after t (never bar t's close), exit at first of
+up%, -down%, or horizon expiry. Returns label in {+1,-1,0} and realized return incl. costs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def triple_barrier(df: pd.DataFrame, horizon: int, up_pct: float, down_pct: float, cost_pct: float = 0.0) -> pd.DataFrame:
    """df: sorted bars with columns open, high, low, close (one asset). horizon in bars.
    Row i is labeled using bars i+1 .. i+horizon (entry = open[i+1])."""
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    n = len(df)
    label = np.zeros(n, dtype=int); ret = np.full(n, np.nan); bars = np.full(n, np.nan)
    up, dn = 1 + up_pct / 100, 1 - down_pct / 100
    for i in range(n - 1):
        entry = o[i + 1]
        if not np.isfinite(entry) or entry <= 0:
            continue
        end = min(i + horizon, n - 1)
        lab, r, k = 0, np.nan, np.nan
        for j in range(i + 1, end + 1):
            hit_up, hit_dn = h[j] >= entry * up, l[j] <= entry * dn
            if hit_up and hit_dn:      # both inside one bar: assume the stop hit first (pessimistic)
                lab, r, k = -1, dn - 1, j - i; break
            if hit_dn:
                lab, r, k = -1, dn - 1, j - i; break
            if hit_up:
                lab, r, k = 1, up - 1, j - i; break
        if lab == 0:
            if end == n - 1 and (n - 1 - i) < horizon:
                continue               # not enough future bars: leave unlabeled (NaN) instead of guessing
            r, k = c[end] / entry - 1, end - i
        label[i], ret[i], bars[i] = lab, r - 2 * cost_pct / 100, k
    out = pd.DataFrame({"label": label, "ret": ret, "bars": bars}, index=df.index)
    out.loc[out["ret"].isna(), "label"] = np.nan
    return out
