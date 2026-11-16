"""Horizon comparison on ONE frozen dataset.

The first attempt ran train-memecoin three times, but collection grew between runs, so the three horizons saw
spans of 84.8h, 63.4h and 57.0h - different data, not different horizons. Here the features are built once and
the three label sets are cut from that same frame, so the only thing that varies is the horizon.
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from datetime import timedelta
from sklearn.metrics import roc_auc_score
from predix.core.config import settings
from predix.features import memecoin as F
from predix.models import memecoin_walkforward as W

cfg = settings()["labels"]["memecoin"]
up, dn, cost = cfg["up_pct"], cfg["down_pct"], settings()["costs"]["dex_fee_pct"]

x = F.build().sort_values(["chain", "address", "collected_at"]).reset_index(drop=True)
t0, t1 = x["collected_at"].min(), x["collected_at"].max()
print(f"frozen frame: {len(x):,} rows, {x.address.nunique():,} tokens, "
      f"{(t1 - t0).total_seconds() / 3600:.1f}h span\n")

print(f"{'horizon':>8} {'decisions':>10} {'base':>7} {'AUC':>7} {'prec@10%':>9} {'ret@10%':>9} {'ret all':>9}")
for h in (3.0, 6.0, 12.0):
    horizon = int(round(h * 60 / W.BAR_MINUTES))
    d = x.copy()
    rets = [pd.Series(W.label_series(g["price_usd"].to_numpy(float), horizon, up, dn, cost), index=g.index)
            for _, g in d.groupby(["chain", "address"], sort=False)]
    d["ret"] = pd.concat(rets).sort_index()
    d["y"] = (d["ret"] > 0).astype(float)
    d.loc[d["ret"].isna(), "y"] = np.nan
    d = d[d["tradeable"].astype(bool)].dropna(subset=["ret"])

    # Identical fold edges for every horizon: cut from the FROZEN frame's span, not each label set's own span,
    # so a horizon that labels fewer rows does not also get different test windows.
    edges = pd.date_range(t0 + (t1 - t0) / 2, t1, periods=5)
    accs = []
    for i in range(4):
        lo, hi = edges[i], edges[i + 1]
        tr = d[d.collected_at <= lo - timedelta(hours=h)]
        te = d[(d.collected_at > lo) & (d.collected_at <= hi)]
        te = te[~te.address.isin(set(tr.address))]
        if len(tr) < 1000 or len(te) < 200 or te.y.nunique() < 2:
            continue
        first = te.assign(p=W._fit("lgbm", tr)(te[F.FEATURES].to_numpy(float))) \
                  .sort_values("collected_at").groupby("address", as_index=False).first()
        if len(first) < 50 or first.y.nunique() < 2:
            continue
        k = max(1, int(round(len(first) * 0.10)))
        top = first.nlargest(k, "p")
        accs.append(dict(n=len(first), auc=roc_auc_score(first.y, first.p), base=first.y.mean(),
                         prec=top.y.mean(), ret_top=top.ret.mean(), ret_all=first.ret.mean()))
    if not accs:
        print(f"{h:>7.0f}h  no evaluable folds"); continue
    a = pd.DataFrame(accs); w = a["n"]
    print(f"{h:>7.0f}h {int(w.sum()):>10,} {np.average(a.base, weights=w):>6.1%} "
          f"{np.average(a.auc, weights=w):>7.3f} {np.average(a.prec, weights=w):>8.1%} "
          f"{np.average(a.ret_top, weights=w):>+8.2%} {np.average(a.ret_all, weights=w):>+8.2%}")
