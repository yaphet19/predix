"""Pattern memory: remember conditions that keep coming before a memecoin wins or loses, and only those.

A pattern is one or two plain conditions on what a token looked like at decision time, for example
"liquidity fell in the last hour AND sells outnumber buys". Predix tests every such pattern against what happened
next, and remembers one only if it is consistent:

  discovered   it shifts the win rate the same way in nearly every separate 12-hour stretch of the early data
  confirmed    it then does so again, the same way, on later data it was not found on
  remembered   only confirmed patterns are stored as active; `refresh` retires one that stops holding

Why so strict: with ~10,000 pattern candidates, hundreds will look good by luck alone. A pattern has to earn its
place twice, on different days, before it is believed. The final stretch of time is touched by neither step and is
used once, to measure whether the memory helps at all.

Counting is by token, not by row: within each stretch a token contributes one decision (its first), so one busy
token cannot make a pattern look common.

  predix memory mine      find, confirm, test and store patterns; prints the measured result
  predix memory show      list what is remembered
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from .core import db
from .features import memecoin as F

SLICE_H = 12
MIN_N = 25            # tokens a pattern must cover inside one stretch for that stretch to count
MIN_SLICES = 3        # stretches it must be seen in during discovery
SAME_SIGN = 0.8       # share of those stretches that must agree on direction
MIN_LIFT = 0.05       # shift in win rate, in probability points, to be worth remembering
MIN_Z = 2.5
SKIP = {"log_liq", "log_age_h", "snapshots_seen"}          # duplicates of another feature, or collector bookkeeping

DDL = """CREATE TABLE IF NOT EXISTS pattern_memory (
    pattern TEXT, direction TEXT, status TEXT, lift_discovery DOUBLE, lift_confirm DOUBLE, lift_test DOUBLE,
    n_discovery INTEGER, n_confirm INTEGER, slices_agree TEXT, edges TEXT, horizon_h DOUBLE, mined_at TIMESTAMP)"""


def _slices(x: pd.DataFrame, horizon_h: float) -> pd.DataFrame:
    """One decision per token per 12-hour stretch, tagged with the stretch number."""
    t0 = x.collected_at.min()
    x = x.assign(sl=((x.collected_at - t0) / pd.Timedelta(hours=SLICE_H)).astype(int))
    x = x.sort_values("collected_at").drop_duplicates(["chain", "address", "sl"], keep="first")
    # embargo: a decision whose outcome window runs into the next stretch is dropped, so stretches stay separate
    into = (x.collected_at - t0) / pd.Timedelta(hours=1) - x.sl * SLICE_H
    return x[into <= SLICE_H - horizon_h].reset_index(drop=True)


def _edges(disc: pd.DataFrame) -> dict:
    """Low / middle / high cut points per feature, learned on the discovery stretches only."""
    out = {}
    for f in F.FEATURES:
        if f in SKIP:
            continue
        v = disc[f].dropna().to_numpy(float)
        if len(v) < 200:
            continue
        lo, hi = np.quantile(v, [0.2, 0.8])
        if hi > lo:
            out[f] = [float(lo), float(hi)]
    return out


def conditions(x: pd.DataFrame, edges: dict) -> tuple[np.ndarray, list[str]]:
    """Boolean matrix of single conditions: each feature being low (bottom fifth) or high (top fifth)."""
    cols, names = [], []
    for f, (lo, hi) in edges.items():
        v = x[f].to_numpy(float)
        cols += [v <= lo, v >= hi]
        names += [f"{f}:low", f"{f}:high"]
    return np.array(cols, dtype=np.float32).T, names


def _stats(B: np.ndarray, y: np.ndarray, sl: np.ndarray, which: list[int]):
    """Per stretch: how many tokens each single and pair pattern covers, and how its win rate differs from base."""
    ns, lifts = [], []
    for s in which:
        m = sl == s
        b, ys = B[m], y[m].astype(np.float32)
        n = b.T @ b                                    # diagonal = singles, off-diagonal = pairs
        w = b.T @ (b * ys[:, None])
        base = ys.mean() if len(ys) else 0.0
        with np.errstate(invalid="ignore", divide="ignore"):
            lifts.append(np.where(n >= MIN_N, w / n - base, np.nan))
        ns.append(n)
    return np.array(ns), np.array(lifts)


def _name(i: int, j: int, names: list[str]) -> str:
    return names[i] if i == j else f"{names[i]} & {names[j]}"


def mine(horizon_h: float | None = None, write: bool = True, seeds: tuple[int, ...] = (0, 1)) -> dict:
    from .models import memecoin_walkforward as W

    h = horizon_h or W.DEFAULT_HORIZON_H
    full = W.dataset(h)
    x = _slices(full, h)
    order = sorted(x.sl.unique())
    if len(order) < 6:
        return dict(error=f"only {len(order)} stretches of data; need 6")
    n_test = max(1, len(order) // 5)
    n_conf = max(1, len(order) // 5)
    d_sl, c_sl, t_sl = order[:-(n_conf + n_test)], order[-(n_conf + n_test):-n_test], order[-n_test:]

    edges = _edges(x[x.sl.isin(d_sl)])
    B, names = conditions(x, edges)
    y, sl = x.y.to_numpy(float), x.sl.to_numpy()
    k = len(names)
    feat = [n.split(":")[0] for n in names]

    nd, ld = _stats(B, y, sl, d_sl)
    seen = (~np.isnan(ld)).sum(0)
    pos, neg = (ld > 0).sum(0), (ld < 0).sum(0)
    agree = np.maximum(pos, neg) / np.maximum(seen, 1)
    # pooled discovery lift and a z-score against the pooled base rate
    md = np.isin(sl, d_sl)
    b, yd = B[md], y[md].astype(np.float32)
    n_all, w_all, base = b.T @ b, b.T @ (b * yd[:, None]), float(yd.mean())
    with np.errstate(invalid="ignore", divide="ignore"):
        lift = w_all / n_all - base
        z = lift / np.sqrt(base * (1 - base) / n_all)
    ok = (seen >= MIN_SLICES) & (agree >= SAME_SIGN) & (np.abs(lift) >= MIN_LIFT) & (np.abs(z) >= MIN_Z)
    iu = np.triu_indices(k)
    same_feat = np.array([feat[i] == feat[j] and i != j for i, j in zip(*iu)])
    tested = int((~same_feat).sum())
    cand = [(i, j) for (i, j), s in zip(zip(*iu), same_feat) if not s and ok[i, j]]

    _, lc = _stats(B, y, sl, c_sl)
    mc = np.isin(sl, c_sl)
    b, yc = B[mc], y[mc].astype(np.float32)
    nc, wc, base_c = b.T @ b, b.T @ (b * yc[:, None]), float(yc.mean())
    mt = np.isin(sl, t_sl)
    b, yt = B[mt], y[mt].astype(np.float32)
    nt, wt, base_t = b.T @ b, b.T @ (b * yt[:, None]), float(yt.mean())

    rows = []
    for i, j in cand:
        if nc[i, j] < MIN_N:
            continue
        l_c = float(wc[i, j] / nc[i, j] - base_c)
        if np.sign(l_c) != np.sign(lift[i, j]) or abs(l_c) < abs(lift[i, j]) / 2:
            continue
        l_t = float(wt[i, j] / nt[i, j] - base_t) if nt[i, j] >= MIN_N else None
        rows.append(dict(pattern=_name(i, j, names), i=i, j=j, direction="up" if lift[i, j] > 0 else "down",
                         lift_discovery=float(lift[i, j]), lift_confirm=l_c, lift_test=l_t,
                         n_discovery=int(n_all[i, j]), n_confirm=int(nc[i, j]),
                         slices_agree=f"{int(max(pos[i, j], neg[i, j]))}/{int(seen[i, j])}"))
    rows.sort(key=lambda r: -abs(r["lift_confirm"]))

    # the one look at the final stretch: do remembered patterns still point the right way, and does the score help?
    scored = [r for r in rows if r["lift_test"] is not None]
    held = sum(np.sign(r["lift_test"]) == np.sign(r["lift_discovery"]) for r in scored)
    res = dict(horizon_h=h, stretches=dict(discovery=len(d_sl), confirm=len(c_sl), test=len(t_sl)),
               decisions=dict(discovery=int(md.sum()), confirm=int(mc.sum()), test=int(mt.sum())),
               base_rate=dict(discovery=base, confirm=base_c, test=base_t),
               tested=tested, candidates=len(cand), confirmed=len(rows),
               test=dict(scored=len(scored), same_direction=int(held),
                         mean_abs_lift=float(np.mean([abs(r["lift_test"]) for r in scored])) if scored else None),
               patterns=[{k_: v for k_, v in r.items() if k_ not in ("i", "j")} for r in rows])

    if rows:
        res["model"] = _model_test(full, x, rows, B, edges, d_sl + c_sl, t_sl, seeds)
    if write:
        con = db.connect()
        con.execute(DDL)
        con.execute("DELETE FROM pattern_memory")
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if rows:
            df = pd.DataFrame([dict(pattern=r["pattern"], direction=r["direction"], status="active",
                                    lift_discovery=r["lift_discovery"], lift_confirm=r["lift_confirm"],
                                    lift_test=r["lift_test"], n_discovery=r["n_discovery"], n_confirm=r["n_confirm"],
                                    slices_agree=r["slices_agree"], edges=json.dumps(edges), horizon_h=h, mined_at=now)
                               for r in rows])
            con.register("_pm", df)
            con.execute("INSERT INTO pattern_memory SELECT * FROM _pm")
            con.unregister("_pm")
    return res


def score(x: pd.DataFrame, patterns: list[dict], edges: dict) -> np.ndarray:
    """Memory score for each row: the summed, shrunk win-rate shifts of every remembered pattern that matches."""
    B, names = conditions(x, edges)
    ix = {n: i for i, n in enumerate(names)}
    s = np.zeros(len(x))
    for p in patterns:
        parts = p["pattern"].split(" & ")
        hit = np.ones(len(x), dtype=bool)
        for part in parts:
            hit &= B[:, ix[part]] > 0
        s += hit * min(abs(p["lift_discovery"]), abs(p["lift_confirm"])) * (1 if p["direction"] == "up" else -1)
    return s


def _auc(s: np.ndarray, y: np.ndarray) -> float | None:
    pos, neg = s[y > 0], s[y <= 0]
    if not len(pos) or not len(neg):
        return None
    r = pd.Series(np.concatenate([pos, neg])).rank().to_numpy()
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def _model_test(full, x, rows, B, edges, train_sl, test_sl, seeds) -> dict:
    """Does the memory add anything to the existing model? Trained on earlier stretches, scored once on the last,
    on tokens the model never saw, one decision per token."""
    import lightgbm as lgb

    tr, te = x[x.sl.isin(train_sl)], x[x.sl.isin(test_sl)]
    te = te[~te.address.isin(set(tr.address))].drop_duplicates(["chain", "address"])
    if len(te) < 100 or te.y.nunique() < 2:
        return dict(error=f"only {len(te)} unseen test tokens")
    mtr, mte = score(tr, rows, edges), score(te, rows, edges)
    out = dict(test_tokens=int(len(te)), auc_memory_alone=_auc(mte, te.y.to_numpy(float)), runs=[])
    for seed in seeds:
        r = {}
        for name, extra in (("model", False), ("model_plus_memory", True)):
            xa, xb = tr[F.FEATURES].to_numpy(float), te[F.FEATURES].to_numpy(float)
            if extra:
                xa, xb = np.column_stack([xa, mtr]), np.column_stack([xb, mte])
            clf = lgb.LGBMClassifier(n_estimators=250, num_leaves=15, max_depth=5, learning_rate=0.05,
                                     min_child_samples=80, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                                     reg_lambda=5.0, verbose=-1, random_state=seed).fit(xa, tr.y.to_numpy(float))
            r[name] = _auc(clf.predict_proba(xb)[:, 1], te.y.to_numpy(float))
        out["runs"].append(r)
    return out


def remembered() -> pd.DataFrame:
    con = db.connect()
    con.execute(DDL)
    return con.execute("SELECT * EXCLUDE (edges) FROM pattern_memory ORDER BY abs(lift_confirm) DESC").df()


def report(r: dict) -> str:
    if "error" in r:
        return r["error"]
    s, d, b = r["stretches"], r["decisions"], r["base_rate"]
    out = [f"Pattern memory, {r['horizon_h']:g}h horizon",
           f"  data: {s['discovery']} discovery + {s['confirm']} confirm + {s['test']} test stretches of {SLICE_H}h "
           f"({d['discovery']:,} / {d['confirm']:,} / {d['test']:,} token decisions)",
           f"  win rate: {b['discovery']:.1%} / {b['confirm']:.1%} / {b['test']:.1%}",
           f"  patterns tested {r['tested']:,} -> consistent in discovery {r['candidates']:,} -> confirmed later {r['confirmed']:,}"]
    t = r["test"]
    if t["scored"]:
        out.append(f"  final stretch: {t['same_direction']} of {t['scored']} remembered patterns still pointed the same way, "
                   f"mean shift {t['mean_abs_lift']:.1%}")
    m = r.get("model")
    if m and "runs" in m:
        out.append(f"  memory score alone, AUC on {m['test_tokens']:,} unseen tokens: {m['auc_memory_alone']:.3f}")
        for i, run in enumerate(m["runs"]):
            out.append(f"  seed {i}: model {run['model']:.3f}, model + memory {run['model_plus_memory']:.3f}")
    elif m:
        out.append(f"  model test not run: {m['error']}")
    for p in r["patterns"][:15]:
        lt = "n/a" if p["lift_test"] is None else f"{p['lift_test']:+.1%}"
        out.append(f"    {p['direction']:<4} {p['pattern']:<58} {p['lift_discovery']:+.1%} / {p['lift_confirm']:+.1%} / {lt}"
                   f"  ({p['slices_agree']} stretches, n={p['n_discovery']})")
    return "\n".join(out)
