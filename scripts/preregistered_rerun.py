"""The pre-registered 100-hour re-test.

Four findings were recorded during the first ~60-90 hours of collection, each with a note saying it would be
re-measured once the span passed 100 hours, on data that did not inform it. This is that re-measurement. It runs
everything off ONE frozen frame so nothing can be confounded by the dataset growing mid-run, which is the exact
mistake that produced a false "horizon does not matter" result the first time.

What is being tested, and what counts as a pass:
  1. Walk-forward decision-level AUC on unseen tokens (~0.747 before). Any value is a result; decay is expected.
  2. Calibration: raw Brier beat isotonic AND beat always-predicting-the-base-rate. Does that still hold?
  3. Horizon ordering: 3h > 6h > 12h, monotonic. Does the ordering survive? Only if it does should the default move.
  4. Ablation: FLOW and LIQUIDITY carry it, HOLDERS alone is chance. Run TWICE here, since the between-run spread
     was measured at ~±0.02 and single runs are not trustworthy below that.

Nothing is changed by this script. It measures and prints.
"""
import warnings; warnings.filterwarnings("ignore")
import sys, numpy as np, pandas as pd
from datetime import timedelta
from sklearn.metrics import roc_auc_score, brier_score_loss
sys.path.insert(0, "scripts")
from predix.core.config import settings
from predix.features import memecoin as F
from predix.models import memecoin_walkforward as W

CACHE = "/tmp/claude-0/-home-user-predix/b8c140e3-ba86-5eb0-91a3-80e7f3064924/scratchpad/rerun_frame.parquet"
cfg = settings()["labels"]["memecoin"]
up, dn, cost = cfg["up_pct"], cfg["down_pct"], settings()["costs"]["dex_fee_pct"]

import pathlib
if pathlib.Path(CACHE).exists():
    x = pd.read_parquet(CACHE)
else:
    x = F.build().sort_values(["chain", "address", "collected_at"]).reset_index(drop=True)
    x.to_parquet(CACHE)
T0, T1 = x.collected_at.min(), x.collected_at.max()
SPAN = (T1 - T0).total_seconds() / 3600
print(f"FROZEN FRAME: {len(x):,} rows, {x.address.nunique():,} tokens, {SPAN:.1f}h "
      f"({T0:%d %b %H:%M} to {T1:%d %b %H:%M})\n")


def label(h: float) -> pd.DataFrame:
    horizon = int(round(h * 60 / W.BAR_MINUTES))
    d = x.copy()
    r = [pd.Series(W.label_series(g.price_usd.to_numpy(float), horizon, up, dn, cost), index=g.index)
         for _, g in d.groupby(["chain", "address"], sort=False)]
    d["ret"] = pd.concat(r).sort_index()
    d["y"] = (d.ret > 0).astype(float)
    d.loc[d.ret.isna(), "y"] = np.nan
    return d[d.tradeable.astype(bool)].dropna(subset=["ret"])


def folds(d, h):
    """Identical edges from the FROZEN span for every horizon, so horizons differ and nothing else does."""
    e = pd.date_range(T0 + (T1 - T0) / 2, T1, periods=5)
    for i in range(4):
        tr = d[d.collected_at <= e[i] - timedelta(hours=h)]
        te = d[(d.collected_at > e[i]) & (d.collected_at <= e[i + 1])]
        te = te[~te.address.isin(set(tr.address))]
        if len(tr) >= 1000 and len(te) >= 200 and te.y.nunique() > 1:
            yield tr, te


def decisions(tr, te, feats, seed=None):
    import lightgbm as lgb
    clf = lgb.LGBMClassifier(n_estimators=250, num_leaves=15, max_depth=5, learning_rate=0.05,
                             min_child_samples=80, subsample=0.8, colsample_bytree=0.8, reg_lambda=5.0,
                             verbose=-1, random_state=seed or 0).fit(tr[feats].to_numpy(float), tr.y.to_numpy(float))
    f = te.assign(p=clf.predict_proba(te[feats].to_numpy(float))[:, 1]) \
          .sort_values("collected_at").groupby("address", as_index=False).first()
    return f if len(f) >= 50 and f.y.nunique() > 1 else None


# ---------------------------------------------------------------- 1 + 3: horizons, incl. the headline 6h
print("=" * 72)
print("HORIZON SWEEP + WALK-FORWARD  (decision-level, unseen tokens only)")
print(f"  {'horizon':>8} {'decisions':>10} {'base':>7} {'AUC':>7} {'prec@10%':>9} {'ret@10%':>9}")
frames = {}
for h in (3.0, 6.0, 12.0):
    d = label(h)
    frames[h] = d
    acc = []
    for tr, te in folds(d, h):
        f = decisions(tr, te, F.FEATURES)
        if f is None:
            continue
        k = max(1, int(round(len(f) * 0.10)))
        t = f.nlargest(k, "p")
        acc.append(dict(n=len(f), auc=roc_auc_score(f.y, f.p), base=f.y.mean(),
                        prec=t.y.mean(), ret=t.ret.mean()))
    if not acc:
        print(f"  {h:>7.0f}h  no evaluable folds"); continue
    a = pd.DataFrame(acc); w = a.n
    print(f"  {h:>7.0f}h {int(w.sum()):>10,} {np.average(a.base, weights=w):>6.1%} "
          f"{np.average(a.auc, weights=w):>7.3f} {np.average(a.prec, weights=w):>8.1%} "
          f"{np.average(a.ret, weights=w):>+8.2%}")

# ---------------------------------------------------------------- 2: calibration at the 6h default
print("\n" + "=" * 72)
print("CALIBRATION  (6h, decision grain, isotonic fitted on an embargoed slice of train)")
d6 = frames[6.0]
ys, praw, pcal = [], [], []
for tr, te in folds(d6, 6.0):
    fit = W._fit_calibrated("lgbm", tr, 6.0)
    if fit is None:
        continue
    raw, cal = fit
    z = te[F.FEATURES].to_numpy(float)
    f = te.assign(_r=raw(z), _c=cal(z)).sort_values("collected_at").groupby("address", as_index=False).first()
    ys.append(f.y.to_numpy(float)); praw.append(f._r.to_numpy(float)); pcal.append(f._c.to_numpy(float))
if ys:
    y = np.concatenate(ys); pr = np.clip(np.concatenate(praw), 0, 1); pc = np.clip(np.concatenate(pcal), 0, 1)
    print(f"  {len(y):,} decisions, base rate {y.mean():.1%}")
    print(f"  {'always base':<14} Brier {brier_score_loss(y, np.full(len(y), y.mean())):.4f}")
    print(f"  {'raw':<14} Brier {brier_score_loss(y, pr):.4f}")
    print(f"  {'isotonic':<14} Brier {brier_score_loss(y, pc):.4f}")
    rel = W._reliability(y, pr)
    for b in rel:
        print(f"    n={int(b['n']):<5} says {b['predicted']:>6.1%}  happened {b['actual']:>6.1%}  "
              f"{b['actual'] - b['predicted']:+.1%}")
else:
    print("  no fold produced enough unseen-token decisions to calibrate")

# ---------------------------------------------------------------- 4: ablation, twice
print("\n" + "=" * 72)
print("ABLATION  (6h, decision-level AUC, run TWICE - deltas under ~0.03 are noise)")
GROUPS = {"PRICE": F.PRICE, "FLOW": F.FLOW, "LIQUIDITY": F.LIQUIDITY,
          "AGE": F.AGE, "SAFETY": F.SAFETY, "HOLDERS": F.HOLDERS}


def auc_for(feats, seed):
    a, n = [], []
    for tr, te in folds(d6, 6.0):
        f = decisions(tr, te, feats, seed)
        if f is None:
            continue
        a.append(roc_auc_score(f.y, f.p)); n.append(len(f))
    return float(np.average(a, weights=n)) if a else float("nan")


for seed in (0, 7):
    base = auc_for(F.FEATURES, seed)
    print(f"\n  run seed={seed}: all {len(F.FEATURES)} features AUC {base:.3f}")
    print(f"    {'group':<10} {'dropped':>9} {'delta':>8} {'alone':>9}")
    for g, cols in GROUPS.items():
        keep = [c for c in F.FEATURES if c not in cols]
        print(f"    {g:<10} {auc_for(keep, seed):>9.3f} {auc_for(keep, seed) - base:>+8.3f} "
              f"{auc_for(cols, seed):>9.3f}")
