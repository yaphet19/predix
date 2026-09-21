"""Walk-forward evaluation for the memecoin module.

Method, and the three places it deliberately costs itself accuracy:

**Labels are read off the same snapshots the paper book trades on.** We hold 5-minute point samples, not bars, so a
barrier can only be recognised at a sample. A spike that rose 60% and fell back between two samples is invisible
here — and it was equally invisible to the book, which could not have traded it either. Labelling on richer data
than the system can act on is the most common way a memecoin backtest lies, so the labels are held to the book's
own information.

**Labels run over the whole price path; the liquidity floor only decides where a trade may open.** Filtering
thin rows out before labelling deletes every rug's collapse (half of all tokens that cross the floor end below
it, median -92% after their last above-floor sample) and scores the model on survivors alone. Here a token that
collapses keeps its collapse inside the barrier window that was watching it.

**Entry is the next snapshot, never the current one.** The features at time t describe what was known at t; the
trade opens at t+1. Otherwise the model is rewarded for acting on a price it has not yet seen.

**Scored twice: on every test row, and on test rows from tokens the model has never seen.** Excluding the
address is not enough to stop a model memorising a token. Its slow-moving features — liquidity, FDV/liquidity,
age, holder concentration — barely move over hours, so they act as a fingerprint, and a token whose rows fall on
both sides of a time split is largely being recalled rather than predicted. Measured here: 52% of test rows
belonged to a token that was in training, and the unseen-token column is the honest one.

**Folds are split by time with an embargo of one full horizon.** Training stops a horizon before the test window
opens, so no training row's outcome overlaps a test row's window. Without it, adjacent 5-minute rows leak their
future into each other and every model looks brilliant.

What this cannot yet do: the collected span is days, not weeks, so folds are hours long and the result is a
statement about the pipeline, not a trustworthy edge. `report()` says so in the output rather than leaving the
reader to infer it.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from ..core import db
from ..core.config import DATA_DIR, settings
from ..features import memecoin as F

MODEL_DIR = DATA_DIR / "models"
BAR_MINUTES = 5


def label_series(price: np.ndarray, horizon: int, up_pct: float, down_pct: float, cost_pct: float) -> np.ndarray:
    """Triple-barrier labels for one token's price samples. Returns realized return per row, NaN where unlabelable.

    Vectorised because the loop version is O(rows x horizon) in Python and this runs over hundreds of thousands of
    rows. For row i the trade opens at price[i+1] and is watched over price[i+2 .. i+1+horizon].
    """
    n = len(price)
    out = np.full(n, np.nan)
    if n < horizon + 2:
        return out
    up, dn = 1 + up_pct / 100, 1 - down_pct / 100
    # Row i enters at price[i+1] and is watched over price[i+2 .. i+1+horizon], so its window starts at i+2 —
    # hence the [2:]. Slicing at [1:] instead includes the entry sample in its own window and ends a bar early,
    # which shifts every label by one bar. Guarded by the hand-computed cases in tests/test_memecoin_labels.py.
    win = np.lib.stride_tricks.sliding_window_view(price, horizon)[2:]
    m = len(win)
    entry = price[1:m + 1]
    ok = np.isfinite(entry) & (entry > 0)

    hit_up = win >= entry[:, None] * up
    hit_dn = win <= entry[:, None] * dn
    any_up, any_dn = hit_up.any(1), hit_dn.any(1)
    # argmax on a boolean row gives the first True; meaningless when the row is all False, hence the any_ masks.
    first_up = np.where(any_up, hit_up.argmax(1), horizon + 1)
    first_dn = np.where(any_dn, hit_dn.argmax(1), horizon + 1)

    ret = np.full(m, np.nan)
    # Same-sample ties resolve to the stop: pessimistic, and matches the simulator's own assumption.
    ret = np.where(any_dn & (first_dn <= first_up), dn - 1, ret)
    ret = np.where(any_up & (first_up < first_dn), up - 1, ret)
    neither = ~any_up & ~any_dn
    ret = np.where(neither, win[:, -1] / np.where(entry > 0, entry, np.nan) - 1, ret)

    out[:m] = np.where(ok, ret - 2 * cost_pct / 100, np.nan)
    return out


DEFAULT_HORIZON_H = 3.0
"""Changed from 6h on 21 Sep, on the pre-registered re-test rather than on the data that first suggested it.

Decision-level AUC on unseen tokens, two frames: 3h 0.734 then 0.740; 6h 0.704 then 0.702; 12h 0.681 then 0.635,
whose top-decile return is now negative. The ordering is monotonic on both frames and the 3h-to-12h gap is about
0.105, five times the +/-0.02 noise floor measured for this pipeline - which is why it is acted on despite the
two frames overlapping by roughly 88% (see the go/no-go log; the re-test was weaker than intended).
"""


def dataset(horizon_h: float = DEFAULT_HORIZON_H, up_pct: float | None = None, down_pct: float | None = None) -> pd.DataFrame:
    """Features joined to the outcome of a trade opened at the next snapshot."""
    cfg = settings()["labels"]["memecoin"]
    up = cfg["up_pct"] if up_pct is None else up_pct
    dn = cfg["down_pct"] if down_pct is None else down_pct
    cost = settings()["costs"]["dex_fee_pct"]
    horizon = int(round(horizon_h * 60 / BAR_MINUTES))

    x = F.build()
    if x.empty:
        return x
    x = x.sort_values(["chain", "address", "collected_at"]).reset_index(drop=True)
    rets = []
    for _, g in x.groupby(["chain", "address"], sort=False):
        rets.append(pd.Series(label_series(g["price_usd"].to_numpy(float), horizon, up, dn, cost), index=g.index))
    x["ret"] = pd.concat(rets).sort_index()
    x["y"] = (x["ret"] > 0).astype(float)
    x.loc[x["ret"].isna(), "y"] = np.nan
    x["horizon_h"] = horizon_h
    # Labelled on the full path above; only now restricted to rows the book could actually have entered.
    return x[x["tradeable"].astype(bool)].dropna(subset=["ret"])


def _fit(model: str, tr: pd.DataFrame):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    xs = tr[F.FEATURES].to_numpy(float)
    y = tr["y"].to_numpy(float)
    if model == "logit":
        # Scaler fitted on the training fold only; medians likewise, so the test fold contributes nothing to either.
        med = np.nanmedian(xs, axis=0)
        # A feature absent from the whole training fold (lp_bonding_curve_pct was, before 18 Sep) gives a NaN
        # median, which propagates through the scaler and makes the fit raise. It carries no training signal, so
        # it is imputed to zero and standardised away rather than dropped, keeping the column layout fixed.
        med = np.where(np.isfinite(med), med, 0.0)
        xs = np.where(np.isfinite(xs), xs, med)
        sc = StandardScaler().fit(xs)
        clf = LogisticRegression(max_iter=2000, C=0.1).fit(sc.transform(xs), y)
        return lambda z: clf.predict_proba(sc.transform(np.where(np.isfinite(z), z, med)))[:, 1]
    import lightgbm as lgb
    clf = lgb.LGBMClassifier(n_estimators=250, num_leaves=15, max_depth=5, learning_rate=0.05,
                             min_child_samples=80, subsample=0.8, colsample_bytree=0.8,
                             reg_lambda=5.0, verbose=-1).fit(xs, y)
    return lambda z: clf.predict_proba(z)[:, 1]


def _metrics(te: pd.DataFrame, p: np.ndarray, k: float = 0.1) -> dict:
    from sklearn.metrics import roc_auc_score

    y, r = te["y"].to_numpy(float), te["ret"].to_numpy(float)
    out = {"n": len(te), "base_rate": float(y.mean()), "ret_all": float(r.mean())}
    out["auc"] = float(roc_auc_score(y, p)) if len(np.unique(y)) > 1 else float("nan")
    cut = np.quantile(p, 1 - k)
    sel = p >= cut
    if sel.sum():
        out["precision_topk"] = float(y[sel].mean())
        out["ret_topk"] = float(r[sel].mean())
        out["n_topk"] = int(sel.sum())
    return out


def _decisions(te: pd.DataFrame, p: np.ndarray, k: float = 0.1) -> dict:
    """Score one decision per token instead of one per row.

    A token contributes ~200 correlated rows to a test window, all of them the same call repeated, so row counts
    badly overstate how much evidence there is. The book enters a token once, at the first moment it qualifies,
    so that is the row scored here and the count reported is decisions, not rows.
    """
    from sklearn.metrics import roc_auc_score

    f = te.assign(_p=p).sort_values("collected_at").groupby("address", as_index=False).first()
    if len(f) < 30 or f["y"].nunique() < 2:
        return {}
    n_top = max(1, int(round(len(f) * k)))
    top = f.nlargest(n_top, "_p")
    return {"decisions": len(f), "n_top": n_top, "auc": float(roc_auc_score(f["y"], f["_p"])),
            "base_rate": float(f["y"].mean()), "precision_topk": float(top["y"].mean()),
            "ret_all": float(f["ret"].mean()), "ret_topk": float(top["ret"].mean())}


def run(horizon_h: float = DEFAULT_HORIZON_H, models: tuple[str, ...] = ("logit", "lgbm"),
        n_folds: int = 4, write: bool = True) -> dict:
    """Expanding-window walk-forward over the collected span, embargoed by one horizon."""
    d = dataset(horizon_h)
    if d.empty or len(d) < 2000:
        return {"error": f"only {len(d)} labelled rows; not enough to evaluate"}

    t0, t1 = d["collected_at"].min(), d["collected_at"].max()
    span_h = (t1 - t0).total_seconds() / 3600
    # Reserve the first half for an initial training window, then cut the rest into equal test windows.
    test_start = t0 + timedelta(hours=span_h / 2)
    edges = pd.date_range(test_start, t1, periods=n_folds + 1)
    embargo = timedelta(hours=horizon_h)

    folds, summary = [], {m: [] for m in models}
    for i in range(n_folds):
        lo, hi = edges[i], edges[i + 1]
        tr = d[d["collected_at"] <= lo - embargo]
        te = d[(d["collected_at"] > lo) & (d["collected_at"] <= hi)]
        if len(tr) < 500 or len(te) < 200 or te["y"].nunique() < 2:
            continue
        # Rows from tokens that never appear in training. Scored separately because a model can recall a token
        # it has already seen from its slow-moving features alone, and that recall is not a prediction.
        unseen = ~te["address"].isin(set(tr["address"]))
        for m in models:
            try:
                pred = _fit(m, tr)
                p = pred(te[F.FEATURES].to_numpy(float))
                met = _metrics(te, p)
                met["unseen_share"] = float(unseen.mean())
                if unseen.sum() >= 200 and te.loc[unseen, "y"].nunique() > 1:
                    met["unseen"] = _metrics(te[unseen], p[unseen.to_numpy()])
                    dec = _decisions(te[unseen], p[unseen.to_numpy()])
                    if dec:
                        met["decisions"] = dec
            except Exception as e:                       # a fold that cannot be fitted is reported, not hidden
                met = {"error": str(e)[:120], "n": len(te)}
            met.update(fold=i, train_n=len(tr), test_end=hi.isoformat())
            summary[m].append(met)
        folds.append((lo, hi, len(tr), len(te)))

    result = {"horizon_h": horizon_h, "span_h": round(span_h, 1), "rows": len(d),
              "tokens": int(d["address"].nunique()), "folds": len(folds), "models": {}}
    for m, rows in summary.items():
        ok = [r for r in rows if "auc" in r and np.isfinite(r["auc"])]
        if not ok:
            result["models"][m] = {"error": "no evaluable folds"}
            continue
        w = np.array([r["n"] for r in ok], float)
        result["models"][m] = {
            "folds": len(ok),
            "auc": float(np.average([r["auc"] for r in ok], weights=w)),
            "base_rate": float(np.average([r["base_rate"] for r in ok], weights=w)),
            "precision_topk": float(np.average([r.get("precision_topk", np.nan) for r in ok], weights=w)),
            "ret_all": float(np.average([r["ret_all"] for r in ok], weights=w)),
            "ret_topk": float(np.average([r.get("ret_topk", np.nan) for r in ok], weights=w)),
            "per_fold_auc": [round(r["auc"], 3) for r in ok],
            "unseen_share": float(np.average([r.get("unseen_share", np.nan) for r in ok], weights=w)),
        }
        un = [r["unseen"] for r in ok if "unseen" in r and np.isfinite(r["unseen"].get("auc", np.nan))]
        if un:
            uw = np.array([r["n"] for r in un], float)
            result["models"][m]["unseen"] = {
                "folds": len(un), "n": int(sum(r["n"] for r in un)),
                "auc": float(np.average([r["auc"] for r in un], weights=uw)),
                "base_rate": float(np.average([r["base_rate"] for r in un], weights=uw)),
                "precision_topk": float(np.average([r.get("precision_topk", np.nan) for r in un], weights=uw)),
                "ret_all": float(np.average([r["ret_all"] for r in un], weights=uw)),
                "ret_topk": float(np.average([r.get("ret_topk", np.nan) for r in un], weights=uw)),
                "per_fold_auc": [round(r["auc"], 3) for r in un],
            }
        dd = [r["decisions"] for r in ok if "decisions" in r]
        if dd:
            dw = np.array([r["decisions"] for r in dd], float)
            result["models"][m]["decisions"] = {
                "folds": len(dd), "decisions": int(sum(r["decisions"] for r in dd)),
                "n_top": int(sum(r["n_top"] for r in dd)),
                **{k: float(np.average([r[k] for r in dd], weights=dw))
                   for k in ("auc", "base_rate", "precision_topk", "ret_all", "ret_topk")},
            }

    if write and result["models"]:
        def _flat(mm: dict):
            for k, v in mm.items():
                if isinstance(v, (int, float)) and np.isfinite(v):
                    yield k, v
                elif k in ("unseen", "decisions") and isinstance(v, dict):
                    for k2, v2 in v.items():
                        if isinstance(v2, (int, float)) and np.isfinite(v2):
                            yield f"{k}_{k2}", v2

        rows = [dict(model_version=f"memecoin_{m}_v1", module="memecoin", fold_end=None,
                     metric=k, value=float(v), computed_at=datetime.utcnow())
                for m, mm in result["models"].items() for k, v in _flat(mm)]
        if rows:
            db.insert_df("model_metrics", pd.DataFrame(rows))
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        (MODEL_DIR / f"memecoin_walkforward_{int(horizon_h)}h.json").write_text(json.dumps(result, indent=1))
    return result


def report(r: dict) -> str:
    """Human-readable result. Leads with the unseen-token column, because that is the one that means anything."""
    if "error" in r:
        return f"Memecoin walk-forward: {r['error']}"
    out = [f"Memecoin walk-forward, {r['horizon_h']:g}h horizon",
           f"  {r['rows']:,} labelled observations over {r['tokens']:,} tokens, {r['span_h']}h of collection, "
           f"{r['folds']} folds", "",
           "  Two scorings per model. 'all' includes test rows from tokens that were also in training; 'unseen'",
           "  keeps only tokens the model has never met. 'decisions' keeps one row per unseen token — the first",
           "  moment the book could have entered it — because a token's ~200 rows in a window are one call",
           "  repeated, and counting them as independent overstates the evidence several hundredfold.", "",
           f"  {'model':<14} {'AUC':>6} {'base':>7} {'prec@10%':>9} {'ret all':>9} {'ret@10%':>9}"]
    best = 0.0
    for m, mm in r["models"].items():
        if "error" in mm:
            out.append(f"  {m:<14} {mm['error']}")
            continue
        out.append(f"  {m + ' all':<14} {mm['auc']:>6.3f} {mm['base_rate']:>7.1%} {mm['precision_topk']:>9.1%} "
                   f"{mm['ret_all']:>+9.2%} {mm['ret_topk']:>+9.2%}")
        u = mm.get("unseen")
        if u:
            out.append(f"  {m + ' unseen':<14} {u['auc']:>6.3f} {u['base_rate']:>7.1%} {u['precision_topk']:>9.1%} "
                       f"{u['ret_all']:>+9.2%} {u['ret_topk']:>+9.2%}")
            best = max(best, (mm.get("decisions") or u)["auc"])
        else:
            out.append(f"  {m + ' unseen':<14} too few unseen-token rows to score")
        dc = mm.get("decisions")
        if dc:
            out.append(f"  {m + ' decisions':<14} {dc['auc']:>6.3f} {dc['base_rate']:>7.1%} "
                       f"{dc['precision_topk']:>9.1%} {dc['ret_all']:>+9.2%} {dc['ret_topk']:>+9.2%}"
                       f"   ({dc['decisions']} decisions, {dc['n_top']} taken)")

    share = next((mm.get("unseen_share") for mm in r["models"].values()
                  if isinstance(mm, dict) and mm.get("unseen_share") is not None), None)
    if share is not None and np.isfinite(share):
        out += ["", f"  {1 - share:.0%} of test rows came from a token that was in the training window."]
    out += ["", f"  Read this as a pipeline check, not an edge: with only {r['span_h']:.0f} hours collected the "
                "folds are hours long and a single busy token can move a whole fold."]
    if best:
        out.append(f"  Best unseen-token AUC {best:.3f} against 0.500 for a coin flip. "
                   + ("Nothing here justifies shipping a signal." if best < 0.55 else
                      "Above chance, but on hours-long folds and days of data; re-run on weeks before acting."))
    else:
        out.append("  No unseen-token score, so nothing here justifies shipping a signal.")
    return "\n".join(out)


def _fit_calibrated(model: str, tr: pd.DataFrame, horizon_h: float, calib_frac: float = 0.3):
    """Fit the model, then fit isotonic regression on a later, disjoint slice of the same training fold.

    The calibration slice has to be data the base model never saw. Fitting isotonic on the model's own training
    rows teaches it to undo overconfidence the model does not show there, which produces a reliability curve that
    looks excellent and means nothing. So the training fold is cut by time: the earlier part fits the model, the
    later part fits the calibrator, and a full horizon is embargoed between them for the same reason the outer
    folds are embargoed — adjacent 5-minute rows share outcome windows.
    """
    from sklearn.isotonic import IsotonicRegression

    t0, t1 = tr["collected_at"].min(), tr["collected_at"].max()
    cut = t1 - timedelta(hours=(t1 - t0).total_seconds() / 3600 * calib_frac)
    fit = tr[tr["collected_at"] <= cut - timedelta(hours=horizon_h)]
    cal = tr[tr["collected_at"] > cut]
    if len(fit) < 500 or len(cal) < 200 or cal["y"].nunique() < 2:
        return None
    raw = _fit(model, fit)
    iso = IsotonicRegression(out_of_bounds="clip").fit(raw(cal[F.FEATURES].to_numpy(float)),
                                                      cal["y"].to_numpy(float))
    return raw, (lambda z: iso.predict(raw(z)))


def _reliability(y: np.ndarray, p: np.ndarray, bins: int = 5) -> list[dict]:
    """Equal-count bins, not equal-width. Predictions cluster hard, so equal-width bins leave most of them empty."""
    if len(y) < bins * 10:
        return []
    edges = np.unique(np.quantile(p, np.linspace(0, 1, bins + 1)))
    if len(edges) < 3:
        return []
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, len(edges) - 2)
    return [{"n": int(m.sum()), "predicted": float(p[m].mean()), "actual": float(y[m].mean())}
            for b in range(len(edges) - 1) if (m := idx == b).sum() >= 5]


def calibration(horizon_h: float = DEFAULT_HORIZON_H, model: str = "lgbm", n_folds: int = 4, write: bool = True) -> dict:
    """Is the model's confidence a probability, or just a ranking?

    A position size cannot be set from a ranking. `report()` above shows the model ranks unseen tokens well above
    chance, but ranking well and being right about "65%" are different claims, and only the second one can size a
    trade. Measured at decision grain (one row per unseen token) for the same reason the headline is.
    """
    from sklearn.metrics import brier_score_loss

    d = dataset(horizon_h)
    if d.empty or len(d) < 2000:
        return {"error": f"only {len(d)} labelled rows; not enough to evaluate"}
    t0, t1 = d["collected_at"].min(), d["collected_at"].max()
    span_h = (t1 - t0).total_seconds() / 3600
    edges = pd.date_range(t0 + timedelta(hours=span_h / 2), t1, periods=n_folds + 1)
    embargo = timedelta(hours=horizon_h)

    rows = []
    for i in range(n_folds):
        lo, hi = edges[i], edges[i + 1]
        tr = d[d["collected_at"] <= lo - embargo]
        te = d[(d["collected_at"] > lo) & (d["collected_at"] <= hi)]
        te = te[~te["address"].isin(set(tr["address"]))]
        if len(tr) < 1000 or len(te) < 200:
            continue
        fitted = _fit_calibrated(model, tr, horizon_h)
        if fitted is None:
            continue
        raw, cal = fitted
        x = te[F.FEATURES].to_numpy(float)
        dec = te.assign(_raw=raw(x), _cal=cal(x)).sort_values("collected_at").groupby("address", as_index=False).first()
        if len(dec) < 50 or dec["y"].nunique() < 2:
            continue
        rows.append(dec)

    if not rows:
        return {"error": "no fold produced enough unseen-token decisions to calibrate"}
    a = pd.concat(rows, ignore_index=True)
    y = a["y"].to_numpy(float)
    out = {"horizon_h": horizon_h, "model": model, "folds": len(rows), "decisions": len(a),
           "base_rate": float(y.mean()), "span_h": round(span_h, 1)}
    for tag, col in (("raw", "_raw"), ("calibrated", "_cal")):
        p = a[col].to_numpy(float)
        rel = _reliability(y, p)
        # Expected calibration error: how far predicted sits from actual, weighted by how many fall in each bin.
        ece = (sum(b["n"] * abs(b["predicted"] - b["actual"]) for b in rel) / len(a)) if rel else float("nan")
        out[tag] = {"brier": float(brier_score_loss(y, np.clip(p, 0, 1))), "ece": float(ece), "bins": rel}
    # Brier of always predicting the base rate. Beating it is the minimum bar for a probability to be worth having.
    out["brier_base_rate"] = float(brier_score_loss(y, np.full(len(y), y.mean())))

    if write:
        # Bins are flattened one metric per cell so the report page can read them back without a second table.
        rows = [dict(model_version=f"memecoin_{model}_cal_v1", module="memecoin_calibration", fold_end=None,
                     metric=k, value=float(v), computed_at=datetime.utcnow())
                for k, v in (("decisions", out["decisions"]), ("base_rate", out["base_rate"]),
                             ("folds", out["folds"]), ("span_h", out["span_h"]),
                             ("brier_base_rate", out["brier_base_rate"]))]
        for tag in ("raw", "calibrated"):
            for k in ("brier", "ece"):
                if np.isfinite(out[tag][k]):
                    rows.append(dict(model_version=f"memecoin_{model}_cal_v1", module="memecoin_calibration",
                                     fold_end=None, metric=f"{tag}_{k}", value=float(out[tag][k]),
                                     computed_at=datetime.utcnow()))
            for i, b in enumerate(out[tag]["bins"]):
                for k in ("n", "predicted", "actual"):
                    rows.append(dict(model_version=f"memecoin_{model}_cal_v1", module="memecoin_calibration",
                                     fold_end=None, metric=f"{tag}_bin{i}_{k}", value=float(b[k]),
                                     computed_at=datetime.utcnow()))
        db.insert_df("model_metrics", pd.DataFrame(rows))
    return out


def calibration_report(r: dict) -> str:
    if "error" in r:
        return f"Memecoin calibration: {r['error']}"
    out = [f"Memecoin calibration, {r['horizon_h']:g}h horizon, {r['model']}",
           f"  {r['decisions']:,} decisions over {r['folds']} folds, {r['span_h']}h of collection, "
           f"base rate {r['base_rate']:.1%}",
           "  Isotonic fitted on a later, embargoed slice of each training fold, never on the test fold.", ""]
    out.append(f"  {'':<12} {'Brier':>7} {'cal. error':>11}")
    out.append(f"  {'always base':<12} {r['brier_base_rate']:>7.4f} {'':>11}")
    for tag in ("raw", "calibrated"):
        out.append(f"  {tag:<12} {r[tag]['brier']:>7.4f} {r[tag]['ece']:>11.1%}")
    for tag in ("raw", "calibrated"):
        if not r[tag]["bins"]:
            continue
        out += ["", f"  {tag} reliability ({'says' :>8} vs {'happened':>8}, by equal-count bin)"]
        for b in r[tag]["bins"]:
            gap = b["actual"] - b["predicted"]
            out.append(f"    n={b['n']:<5} says {b['predicted']:>6.1%}   happened {b['actual']:>6.1%}   "
                       f"{gap:+.1%}")
    raw_b, cal_b, base_b = r["raw"]["brier"], r["calibrated"]["brier"], r["brier_base_rate"]
    out += ["", "  Brier: lower is better; beating 'always base' is the minimum bar for a number that claims to be",
            "  a probability rather than a ranking."]
    best = min(raw_b, cal_b)
    if best >= base_b:
        out.append("  Neither beats always predicting the base rate. The model ranks better than it knows, so its "
                   "confidence cannot size a position.")
    else:
        out.append(f"  {'Raw' if raw_b <= cal_b else 'Calibrated'} scores best at {best:.4f} against "
                   f"{base_b:.4f} for always predicting the base rate.")
        if raw_b < cal_b:
            out.append("  Isotonic made it WORSE, so do not add that layer: the calibration slice is small enough "
                       "that the calibrator overfits it and compresses the range it was meant to correct.")
    # The top bin is the one a position size would be read off, so it gets called out whatever the averages say.
    top = (r["raw"] if raw_b <= cal_b else r["calibrated"])["bins"]
    if top:
        b = top[-1]
        gap = b["actual"] - b["predicted"]
        if gap < -0.03:
            out.append(f"  The most confident bin still overstates: says {b['predicted']:.1%}, happens "
                       f"{b['actual']:.1%} ({gap:+.1%} over {b['n']} decisions). Size off the actual, not the "
                       "stated number.")
    return "\n".join(out)
