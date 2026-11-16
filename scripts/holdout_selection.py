"""A clean selection protocol, which this project has lacked all along.

The ablation found that LIQUIDITY alone scores higher than all 34 features together, on both seeds. That points
at real overfitting and it is tempting to just adopt the smaller model. Doing so off the same frame is the error
this project keeps catching in itself: whichever feature set wins on the data you are reporting is partly winning
by luck, and the reported score is then a selection artefact rather than a measurement.

So the protocol here separates the two jobs completely:

  SELECTION WINDOW   everything before the last `HOLDOUT_H` hours. Every candidate feature set is scored here,
                     as many times as you like. This window is spent; its numbers are not evidence of anything.
  HELD-OUT WINDOW    the final `HOLDOUT_H` hours. Touched ONCE, by the single set chosen above, plus the
                     incumbent for comparison. Look at it twice and it stops being held out.

The held-out score is the only number here that means anything, and it is reported alongside the incumbent's so
the comparison is like for like.
"""
import warnings; warnings.filterwarnings("ignore")
import pathlib, numpy as np, pandas as pd
from datetime import timedelta
from sklearn.metrics import roc_auc_score
from predix.core.config import settings
from predix.features import memecoin as F
from predix.models import memecoin_walkforward as W

HOLDOUT_H = 12.0
FRAME = "/tmp/claude-0/-home-user-predix/b8c140e3-ba86-5eb0-91a3-80e7f3064924/scratchpad/rerun_frame.parquet"
cfg = settings()["labels"]["memecoin"]

x = pd.read_parquet(FRAME) if pathlib.Path(FRAME).exists() else F.build()
x = x.sort_values(["chain", "address", "collected_at"]).reset_index(drop=True)
h = W.DEFAULT_HORIZON_H
horizon = int(round(h * 60 / W.BAR_MINUTES))
r = [pd.Series(W.label_series(g.price_usd.to_numpy(float), horizon, cfg["up_pct"], cfg["down_pct"],
                              settings()["costs"]["dex_fee_pct"]), index=g.index)
     for _, g in x.groupby(["chain", "address"], sort=False)]
x["ret"] = pd.concat(r).sort_index()
x["y"] = (x.ret > 0).astype(float)
x.loc[x.ret.isna(), "y"] = np.nan
d = x[x.tradeable.astype(bool)].dropna(subset=["ret"])

T1 = d.collected_at.max()
CUT = T1 - timedelta(hours=HOLDOUT_H)
sel, hold = d[d.collected_at <= CUT], d[d.collected_at > CUT]
print(f"horizon {h:g}h | selection window to {CUT:%d %b %H:%M} ({len(sel):,} rows), "
      f"held out {HOLDOUT_H:g}h ({len(hold):,} rows)\n")

CANDIDATES = {
    "incumbent (29)": F.FEATURES,
    "LIQUIDITY only (6)": F.LIQUIDITY,
    "FLOW+LIQUIDITY (12)": F.FLOW + F.LIQUIDITY,
    "FLOW+LIQ+PRICE (19)": F.FLOW + F.LIQUIDITY + F.PRICE,
    "FLOW+LIQ+AGE (15)": F.FLOW + F.LIQUIDITY + F.AGE,
}


def fit_score(tr, te, feats, seed):
    import lightgbm as lgb
    te = te[~te.address.isin(set(tr.address))]
    if len(tr) < 1000 or len(te) < 200 or te.y.nunique() < 2:
        return None
    clf = lgb.LGBMClassifier(n_estimators=250, num_leaves=15, max_depth=5, learning_rate=0.05,
                             min_child_samples=80, subsample=0.8, colsample_bytree=0.8, reg_lambda=5.0,
                             verbose=-1, random_state=seed).fit(tr[feats].to_numpy(float), tr.y.to_numpy(float))
    f = te.assign(p=clf.predict_proba(te[feats].to_numpy(float))[:, 1]) \
          .sort_values("collected_at").groupby("address", as_index=False).first()
    if len(f) < 50 or f.y.nunique() < 2:
        return None
    k = max(1, int(round(len(f) * 0.10)))
    t = f.nlargest(k, "p")
    return dict(n=len(f), auc=roc_auc_score(f.y, f.p), prec=t.y.mean(), ret=t.ret.mean())


# ---------------------------------------------------------------- selection window (spent, not evidence)
print("SELECTION WINDOW — scored freely here; these numbers are NOT evidence")
print(f"  {'feature set':<22} {'AUC':>7} {'prec@10%':>9} {'ret@10%':>9}")
t0 = sel.collected_at.min()
edges = pd.date_range(t0 + (CUT - t0) / 2, CUT, periods=4)
best, best_auc = None, -1.0
for name, feats in CANDIDATES.items():
    acc = []
    for i in range(3):
        tr = sel[sel.collected_at <= edges[i] - timedelta(hours=h)]
        te = sel[(sel.collected_at > edges[i]) & (sel.collected_at <= edges[i + 1])]
        for seed in (0, 7):
            s = fit_score(tr, te, feats, seed)
            if s:
                acc.append(s)
    if not acc:
        print(f"  {name:<22}   no evaluable folds"); continue
    a = pd.DataFrame(acc); w = a.n
    auc = float(np.average(a.auc, weights=w))
    print(f"  {name:<22} {auc:>7.3f} {np.average(a.prec, weights=w):>8.1%} "
          f"{np.average(a.ret, weights=w):>+8.2%}")
    if auc > best_auc and name != "incumbent (29)":
        best, best_auc = name, auc

print(f"\n  chosen on the selection window alone: {best}")

# ---------------------------------------------------------------- held out (touched once)
print("\nHELD-OUT WINDOW — touched once, by the incumbent and the chosen set only")
print(f"  {'feature set':<22} {'AUC':>7} {'prec@10%':>9} {'ret@10%':>9} {'decisions':>10}")
tr_all = sel
for name in ("incumbent (29)", best):
    acc = [s for seed in (0, 7) if (s := fit_score(tr_all, hold, CANDIDATES[name], seed))]
    if not acc:
        print(f"  {name:<22}   not evaluable on the held-out window"); continue
    a = pd.DataFrame(acc); w = a.n
    print(f"  {name:<22} {np.average(a.auc, weights=w):>7.3f} {np.average(a.prec, weights=w):>8.1%} "
          f"{np.average(a.ret, weights=w):>+8.2%} {int(a.n.iloc[0]):>10,}")
print("\n  The held-out row is the only number here that is a measurement rather than a search result.")
