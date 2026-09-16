"""Walk-forward evaluation for the majors module. Writes model_metrics + predictions, saves the final model.

Label y = 1 if the 7-day trade (entry next open, +8% target, -5% stop, time stop) is profitable after 0.1%/side costs.
Confidence = isotonic-calibrated P(y=1), calibrated only on earlier out-of-sample folds (never on the test fold).
Folds: expanding train window, 8-day embargo, 60-day test windows from 2024-01-01.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ..core import db
from ..core.config import DATA_DIR, settings
from ..features.majors import FEATURES, build
from ..labels import triple_barrier

log = logging.getLogger("predix.models")
MODEL_DIR = DATA_DIR / "models"
H, UP, DN, COST = 7, 8.0, 5.0, 0.10
EMBARGO, TEST_DAYS, FIRST_TEST = 8, 60, "2024-01-01"
MOM_FEATS = ["r7", "r30", "r90", "funding_3d_ann"]
LGB_PARAMS = dict(n_estimators=400, learning_rate=0.02, num_leaves=15, min_child_samples=60, subsample=0.8, subsample_freq=1,
                  colsample_bytree=0.8, reg_lambda=5.0, verbose=-1, random_state=7)


def dataset() -> pd.DataFrame:
    feats = build()
    parts = []
    for s, d in feats.groupby("symbol"):
        lab = triple_barrier(d, H, UP, DN, COST)
        d = d.assign(tb_label=lab["label"], fwd_ret=lab["ret"])
        parts.append(d)
    df = pd.concat(parts)
    df = df[df["fwd_ret"].notna()].copy()
    df["y"] = (df["fwd_ret"] > 0).astype(int)
    df["as_of"] = df.index
    return df.reset_index(drop=True)


def rules_score(x: pd.DataFrame) -> np.ndarray:
    return ((x["r30"] > 0) & (x["funding_3d_ann"].fillna(0) < 30)).astype(float).to_numpy()


def _fit(model: str, tr: pd.DataFrame):
    if model == "rules":
        p1 = tr.loc[rules_score(tr) == 1, "y"].mean(); p0 = tr.loc[rules_score(tr) == 0, "y"].mean()
        return lambda x: np.where(rules_score(x) == 1, p1, p0)
    if model == "logit":
        m = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=500))
        m.fit(tr[MOM_FEATS].fillna(0), tr["y"])
        return lambda x: m.predict_proba(x[MOM_FEATS].fillna(0))[:, 1]
    m = lgb.LGBMClassifier(**LGB_PARAMS)
    m.fit(tr[FEATURES], tr["y"])
    return lambda x: m.predict_proba(x[FEATURES])[:, 1]


def _fold_metrics(te: pd.DataFrame, p: np.ndarray, thr: float) -> dict:
    y, r = te["y"].to_numpy(), te["fwd_ret"].to_numpy()
    k = max(1, int(len(te) * 0.2))
    top = np.argsort(-p)[:k]
    sel = p >= thr
    out = dict(n=len(te), base_rate=y.mean(), auc=roc_auc_score(y, p) if len(set(y)) > 1 else np.nan, brier=brier_score_loss(y, p),
               precision_top20=y[top].mean(), ret_top20=r[top].mean(), ret_all=r.mean(),
               n_signals=int(sel.sum()), precision_signals=y[sel].mean() if sel.any() else np.nan, ret_signals=r[sel].mean() if sel.any() else np.nan,
               tb_hit_signals=(te["tb_label"].to_numpy()[sel] == 1).mean() if sel.any() else np.nan)
    return out


def run(models: tuple[str, ...] = ("rules", "logit", "lgbm"), write: bool = True) -> dict:
    df = dataset()
    thr = settings()["risk"]["confidence_buy_min"]["majors"]
    starts = pd.date_range(pd.Timestamp(FIRST_TEST, tz="UTC"), df["as_of"].max(), freq=f"{TEST_DAYS}D")
    results: dict[str, list] = {m: [] for m in models}
    preds: dict[str, list] = {m: [] for m in models}
    for t0 in starts:
        t1 = t0 + pd.Timedelta(days=TEST_DAYS)
        tr = df[df["as_of"] < t0 - pd.Timedelta(days=EMBARGO)]
        te = df[(df["as_of"] >= t0) & (df["as_of"] < t1)]
        if len(tr) < 500 or len(te) < 20:
            continue
        for m in models:
            f = _fit(m, tr)
            raw = np.clip(f(te), 1e-4, 1 - 1e-4)
            # calibrate on earlier out-of-sample predictions only
            hist = pd.concat(preds[m]) if preds[m] else pd.DataFrame()
            if len(hist) >= 300:
                iso = IsotonicRegression(out_of_bounds="clip", y_min=0.01, y_max=0.99).fit(hist["raw"], hist["y"])
                cal = iso.predict(raw)
            else:
                cal = raw
            fold = te[["symbol", "as_of", "y", "fwd_ret", "tb_label"]].copy(); fold["raw"], fold["prob"] = raw, cal
            preds[m].append(fold)
            met = _fold_metrics(te, cal, thr); met.update(model=m, fold_start=t0, fold_end=t1)
            results[m].append(met)
    summary = {}
    now = datetime.now(timezone.utc)
    for m in models:
        allp = pd.concat(preds[m]); res = pd.DataFrame(results[m])
        pooled = _fold_metrics(allp.assign(y=allp["y"]), allp["prob"].to_numpy(), thr)
        # only folds where calibration was active count for calibration quality
        summary[m] = dict(folds=len(res), pooled=pooled, per_fold=res)
        if write:
            rows = [dict(model_version=f"majors_{m}_v1", module="majors", fold_end=r["fold_end"], metric=k, value=float(v), computed_at=now)
                    for _, r in res.iterrows() for k, v in r.items() if k not in ("model", "fold_start", "fold_end") and pd.notna(v)]
            rows += [dict(model_version=f"majors_{m}_v1", module="majors", fold_end=None, metric=f"pooled_{k}", value=float(v), computed_at=now)
                     for k, v in pooled.items() if pd.notna(v)]
            con = db.connect(); con.execute("DELETE FROM model_metrics WHERE model_version=?", [f"majors_{m}_v1"]); con.execute("DELETE FROM predictions WHERE model_version=?", [f"majors_{m}_v1"]); con.close()
            db.insert_df("model_metrics", pd.DataFrame(rows))
            db.insert_df("predictions", pd.DataFrame(dict(module="majors", symbol=allp["symbol"], as_of=allp["as_of"], prob=allp["prob"], label=allp["y"], model_version=f"majors_{m}_v1")))
    if write and "lgbm" in models:
        # final model on everything, calibrator on all out-of-sample predictions
        m = lgb.LGBMClassifier(**LGB_PARAMS).fit(df[FEATURES], df["y"])
        allp = pd.concat(preds["lgbm"])
        iso = IsotonicRegression(out_of_bounds="clip", y_min=0.01, y_max=0.99).fit(allp["raw"], allp["y"])
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        joblib.dump(dict(model=m, calibrator=iso, features=FEATURES, trained_at=now, n_train=len(df), version="majors_lgbm_v1"), MODEL_DIR / "majors_lgbm_v1.joblib")
        imp = pd.Series(m.feature_importances_, index=FEATURES).sort_values(ascending=False)
        (MODEL_DIR / "majors_lgbm_v1_importance.json").write_text(json.dumps(imp.to_dict(), indent=1))
        summary["importance"] = imp
    return summary


def report(summary: dict) -> str:
    lines = ["| model | folds | base rate | AUC | Brier | precision@top20% | ret top20% (7d, after cost) | ret all | signals ≥thr | precision signals | ret signals |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for m, s in summary.items():
        if m == "importance":
            continue
        p = s["pooled"]
        lines.append(f"| {m} | {s['folds']} | {p['base_rate']:.1%} | {p['auc']:.3f} | {p['brier']:.4f} | {p['precision_top20']:.1%} | {p['ret_top20']:+.2%} | {p['ret_all']:+.2%} | {p['n_signals']} | "
                     f"{p['precision_signals']:.1%} | {p['ret_signals']:+.2%} |" if pd.notna(p['precision_signals']) else
                     f"| {m} | {s['folds']} | {p['base_rate']:.1%} | {p['auc']:.3f} | {p['brier']:.4f} | {p['precision_top20']:.1%} | {p['ret_top20']:+.2%} | {p['ret_all']:+.2%} | 0 | — | — |")
    return "\n".join(lines)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    s = run()
    print(report(s))
    if "importance" in s:
        print(s["importance"].head(10))
