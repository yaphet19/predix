"""Which feature groups actually carry the memecoin model's decision-level AUC?

The headline number says the model ranks unseen tokens above chance. It does not say what it is ranking ON, and
there is a specific worry worth settling before any signal ships: if AGE alone carries the result, the model has
learned "newly discovered tokens tend to pump" - a fact about the discovery feed's timing, not about any token.
That would still score well and still be close to worthless, because it is the one thing every other participant
can also see for free.

Each group is measured twice: dropped (how much is lost without it) and alone (how much it carries by itself).
Both are needed - a group can be redundant with another and look useless when dropped while carrying the result
on its own.
"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from datetime import timedelta
from sklearn.metrics import roc_auc_score
from predix.features import memecoin as F
from predix.models import memecoin_walkforward as W

GROUPS = {"PRICE": F.PRICE, "FLOW": F.FLOW, "LIQUIDITY": F.LIQUIDITY,
          "AGE": F.AGE, "SAFETY": F.SAFETY, "HOLDERS": F.HOLDERS}
CACHE = sys.argv[1] if len(sys.argv) > 1 else None


def score(d: pd.DataFrame, feats: list[str], t0, t1) -> tuple[float, int]:
    """Decision-level AUC over unseen tokens, same folds and grain as the headline."""
    edges = pd.date_range(t0 + (t1 - t0) / 2, t1, periods=5)
    aucs, ns = [], []
    for i in range(4):
        lo, hi = edges[i], edges[i + 1]
        tr = d[d.collected_at <= lo - timedelta(hours=6)]
        te = d[(d.collected_at > lo) & (d.collected_at <= hi)]
        te = te[~te.address.isin(set(tr.address))]
        if len(tr) < 1000 or len(te) < 200 or te.y.nunique() < 2:
            continue
        import lightgbm as lgb
        clf = lgb.LGBMClassifier(n_estimators=250, num_leaves=15, max_depth=5, learning_rate=0.05,
                                 min_child_samples=80, subsample=0.8, colsample_bytree=0.8,
                                 reg_lambda=5.0, verbose=-1).fit(tr[feats].to_numpy(float), tr.y.to_numpy(float))
        first = te.assign(p=clf.predict_proba(te[feats].to_numpy(float))[:, 1]) \
                  .sort_values("collected_at").groupby("address", as_index=False).first()
        if len(first) < 50 or first.y.nunique() < 2:
            continue
        aucs.append(roc_auc_score(first.y, first.p)); ns.append(len(first))
    if not aucs:
        return float("nan"), 0
    return float(np.average(aucs, weights=ns)), int(sum(ns))


d = pd.read_parquet(CACHE) if CACHE and __import__("pathlib").Path(CACHE).exists() else W.dataset(6.0)
if CACHE:
    d.to_parquet(CACHE)
t0, t1 = d.collected_at.min(), d.collected_at.max()
print(f"frozen frame: {len(d):,} labelled rows, {d.address.nunique():,} tokens, "
      f"{(t1 - t0).total_seconds() / 3600:.1f}h\n")

base, n = score(d, F.FEATURES, t0, t1)
print(f"all {len(F.FEATURES)} features: AUC {base:.3f} over {n:,} decisions\n")
print(f"  {'group':<10} {'n feats':>7} {'dropped':>9} {'delta':>8} {'alone':>9}")
for g, cols in GROUPS.items():
    keep = [c for c in F.FEATURES if c not in cols]
    a_drop, _ = score(d, keep, t0, t1)
    a_only, _ = score(d, cols, t0, t1)
    print(f"  {g:<10} {len(cols):>7} {a_drop:>9.3f} {a_drop - base:>+8.3f} {a_only:>9.3f}")
