from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from predix.dashboard.ui import empty_state, page_setup, table

LAYOUT = dict(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10))
NAMES = {"pooled_base_rate": "Base rate (share of profitable 7d trades)", "pooled_auc": "AUC (0.5 = coin flip)", "pooled_brier": "Brier score (lower is better)",
         "pooled_precision_top20": "Precision of top-20% most confident", "pooled_ret_top20": "Avg 7d return, top-20% (after cost)", "pooled_ret_all": "Avg 7d return, all days",
         "pooled_n_signals": "Signals above threshold", "pooled_precision_signals": "Precision of signals", "pooled_ret_signals": "Avg 7d return of signals", "pooled_tb_hit_signals": "Signals hitting +8% before -5%"}


def render() -> None:
    page_setup("Model Performance", "Walk-forward results only: every number was computed on data the model had not seen. If a number looks too good, it is treated as a bug until proven otherwise.")
    m = table("SELECT * FROM model_metrics ORDER BY fold_end")
    p = table("SELECT module, prob, label, model_version FROM predictions WHERE label IS NOT NULL")
    if m.empty and p.empty:
        empty_state("model results", "Run `predix train` after `predix backfill`. The majors module is evaluated on 2023–2026 exchange history; the memecoin module needs 3–4 weeks of our own collection first.",
                    ["Pooled and per-fold precision, AUC, Brier score, after-cost returns for three models: rules, momentum logit, gradient boosting",
                     "A reliability plot: when the model says 60%, does it hit ~60%?", "The honest verdict per module: SHIP / DO NOT SHIP"])
        return

    st.subheader("Majors: model ladder, pooled over all walk-forward folds (2024-01 onward)")
    pooled = m[m["fold_end"].isna() & m["metric"].str.startswith("pooled_")].pivot_table(index="metric", columns="model_version", values="value")
    pooled = pooled.reindex([k for k in NAMES if k in pooled.index]).rename(index=NAMES)
    fmt = pooled.copy().astype(object)
    for i, k in enumerate(pooled.index):
        for c in pooled.columns:
            v = pooled.loc[k, c]
            fmt.loc[k, c] = ("—" if pd.isna(v) else (f"{v:.0f}" if "Signals above" in k else (f"{v:+.2%}" if "return" in k else (f"{v:.1%}" if ("Precision" in k or "Base" in k or "hitting" in k) else f"{v:.3f}"))))
    st.dataframe(fmt, width="stretch")
    base = pooled.loc["Base rate (share of profitable 7d trades)"].iloc[0] if "Base rate (share of profitable 7d trades)" in pooled.index else None
    lg = pooled.get("majors_lgbm_v1")
    if lg is not None and base is not None:
        auc, prec = lg.get("AUC (0.5 = coin flip)"), lg.get("Precision of top-20% most confident")
        if pd.notna(auc) and auc < 0.53 and pd.notna(prec) and prec <= base + 0.03:
            st.error(f"**Verdict: DO NOT SHIP majors BUY-CANDIDATE signals as a source of edge.** AUC {auc:.3f} is indistinguishable from a coin flip and the most confident 20% of predictions "
                     f"are not more profitable than a random day ({prec:.1%} vs base rate {base:.1%}). The majors page still publishes regime-aware WATCH/AVOID context, and paper trading continues so this verdict is re-tested as data accumulates.")
        elif pd.notna(auc):
            st.success(f"Gradient boosting shows some out-of-sample edge (AUC {auc:.3f}, top-20% precision {prec:.1%} vs base {base:.1%}). Still provisional until paper trading confirms it after costs.")

    st.subheader("Per-fold precision over time (does any edge persist?)")
    pf = m[m["fold_end"].notna() & m["metric"].isin(["precision_top20", "base_rate"])]
    if not pf.empty:
        fig = go.Figure()
        for mv, g in pf[pf.metric == "precision_top20"].groupby("model_version"):
            fig.add_trace(go.Scatter(x=g["fold_end"], y=g["value"], mode="lines+markers", name=mv.replace("majors_", "").replace("_v1", "")))
        b = pf[(pf.metric == "base_rate") & (pf.model_version == pf.model_version.iloc[0])]
        fig.add_trace(go.Scatter(x=b["fold_end"], y=b["value"], mode="lines", name="base rate", line=dict(dash="dash", color="#9AA3B5")))
        fig.update_layout(height=320, yaxis=dict(range=[0, 1], title="precision of top-20%"), **LAYOUT)
        st.plotly_chart(fig, width="stretch")

    if not p.empty:
        st.subheader("Reliability: stated confidence vs. what actually happened (out-of-sample)")
        st.caption("Points on the dashed line mean the confidence number is honest. Bubble size = number of predictions in that bin.")
        fig = go.Figure(); fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dash", color="#9AA3B5"), name="perfect"))
        for mv, g in p.groupby("model_version"):
            bins = np.linspace(0, 1, 11)
            g = g.assign(b=np.clip(np.digitize(g["prob"], bins) - 1, 0, 9))
            agg = g.groupby("b").agg(conf=("prob", "mean"), hit=("label", "mean"), n=("label", "size")).reset_index()
            fig.add_trace(go.Scatter(x=agg["conf"], y=agg["hit"], mode="lines+markers", name=mv.replace("majors_", "").replace("_v1", ""),
                                     marker=dict(size=np.clip(agg["n"] / agg["n"].max() * 28, 6, 28)), text=agg["n"], hovertemplate="conf %{x:.2f} · hit %{y:.2f} · n=%{text}"))
        fig.update_layout(height=380, xaxis=dict(title="Stated confidence", range=[0, 1]), yaxis=dict(title="Observed hit rate", range=[0, 1]), **LAYOUT)
        st.plotly_chart(fig, width="stretch")

    st.subheader("Memecoin module")
    st.info("No model yet, by design. The memecoin universe is collected point-in-time from launch; a model is trained only once several weeks of that data exist, including every token that died. "
            "Until then the rules baseline is paper-traded and its results appear on the Paper Trading page.")
