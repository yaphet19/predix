"""Majors signals: calibrated model probability -> BUY-CANDIDATE / WATCH / AVOID with reasons and exit rule."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

import joblib
import numpy as np
import pandas as pd

from ..core import db
from ..core.config import settings
from ..features.majors import FEATURES, build
from ..models.walkforward import MODEL_DIR

CORE = {"BTC", "ETH", "SOL"}
WORDS = {
    "r7": ("7-day price change", "%"), "r30": ("30-day price change", "%"), "r90": ("90-day price change", "%"), "r1": ("1-day change", "%"), "r3": ("3-day change", "%"), "r14": ("14-day change", "%"),
    "vol7": ("7-day volatility", "x"), "vol30": ("30-day volatility", "x"), "dist_90d_high": ("distance below 90-day high", "%"), "dist_30d_low": ("distance above 30-day low", "%"),
    "volu_z20": ("volume vs 20-day norm", "z"), "funding_3d_ann": ("3-day funding, annualized", "%pt"), "funding_7d_ann": ("7-day funding, annualized", "%pt"),
    "oi_chg_7d": ("7-day open-interest change", "%"), "ls_ratio": ("long/short account ratio", "x"), "fng": ("Fear & Greed", "pt"), "fng_chg_7d": ("Fear & Greed 7-day change", "pt"),
    "btc_r7": ("BTC 7-day change", "%"), "btc_r30": ("BTC 30-day change", "%"), "rel_btc_30": ("30-day return vs BTC", "%"),
}


def _fmt(k: str, v: float) -> str:
    name, unit = WORDS[k]
    if unit == "%":
        return f"{name} {v*100:+.1f}%"
    if unit == "%pt":
        return f"{name} {v:+.1f}%"
    return f"{name} {v:.2f}" if unit in ("x", "z") else f"{name} {v:.0f}"


def generate(as_of: datetime | None = None) -> pd.DataFrame:
    art = joblib.load(MODEL_DIR / "majors_lgbm_v1.joblib")
    model, iso = art["model"], art["calibrator"]
    feats = build(as_of)
    latest = feats.groupby("symbol").tail(1).copy()
    latest = latest[latest[FEATURES].notna().sum(axis=1) >= 12]
    raw = model.predict_proba(latest[FEATURES])[:, 1]
    prob = iso.predict(np.clip(raw, 1e-4, 1 - 1e-4))
    contrib = model.predict(latest[FEATURES], pred_contrib=True)[:, :-1]
    cfg = settings()
    thr = cfg["risk"]["confidence_buy_min"]["majors"]
    # The model's probability equals the base rate when it has nothing to say. AVOID only when it is clearly below that.
    br = db.query("SELECT value FROM model_metrics WHERE model_version=? AND metric='pooled_base_rate'", [art["version"]])
    base = float(br.iloc[0]["value"]) if not br.empty else 0.4
    avoid = min(cfg["risk"]["confidence_avoid_below"], base - 0.08)
    ex = cfg["exits"]["majors"]
    now = datetime.now(timezone.utc)
    rows = []
    for i, (_, r) in enumerate(latest.iterrows()):
        p = float(prob[i])
        regime_off = (r["btc_r30"] < -0.05) and (r["btc_r7"] < 0)
        action = "BUY-CANDIDATE" if (p >= thr and not regime_off) else ("AVOID" if p < avoid else "WATCH")
        order = np.argsort(-np.abs(contrib[i]))[:4]
        pos = [f"{_fmt(FEATURES[j], r[FEATURES[j]])} (supports)" for j in order if contrib[i][j] > 0 and pd.notna(r[FEATURES[j]])][:3]
        neg = [f"{_fmt(FEATURES[j], r[FEATURES[j]])} (against)" for j in order if contrib[i][j] <= 0 and pd.notna(r[FEATURES[j]])][:2]
        reasons = "; ".join(pos + neg)
        if regime_off:
            reasons = "Market regime is RISK-OFF (BTC down over 7 and 30 days): no new majors buys. " + reasons
        if action == "WATCH" and abs(p - base) < 0.05:
            reasons = f"Model sees no edge here (confidence {p:.0%} ≈ base rate {base:.0%}). " + reasons
        stop = min(max(ex["stop_pct"], ex["atr_mult"] * float(r.get("atr14", 0) or 0) * 100), ex["stop_cap_pct"])
        size = cfg["risk"]["majors_core"]["per_position_pct"] if r["symbol"] in CORE else cfg["risk"]["majors_other"]["per_position_pct"]
        size = size * (1.0 if p >= 0.65 else 0.6)
        inval = (f"Exit if price falls {stop:.1f}% below entry (stop), or rises +{ex['tp_pct']}% (take profit), or after {ex['time_stop_d']} days; "
                 f"also exit if BTC's 30-day return turns negative while 7-day return is negative (regime flip).")
        rows.append(dict(signal_id=uuid.uuid4().hex[:12], module="majors", chain="cex", symbol=r["symbol"], address=None, action=action, confidence=p,
                         reasons=reasons, max_position_pct=float(size), invalidation=inval, zero_risk_line=None, model_version=art["version"],
                         created_at=now, expires_at=now + timedelta(days=1), _stop_pct=stop, _price=float(r["close"])))
    return pd.DataFrame(rows).sort_values("confidence", ascending=False)


def publish(as_of: datetime | None = None) -> pd.DataFrame:
    sig = generate(as_of)
    con = db.connect(); con.execute("UPDATE signals SET expires_at = now() WHERE module='majors' AND expires_at > now()"); con.close()
    db.insert_df("signals", sig.drop(columns=[c for c in sig.columns if c.startswith("_")]))
    return sig
