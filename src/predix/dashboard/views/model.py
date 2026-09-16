from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from predix.dashboard.ui import empty_state, page_setup, table


def render() -> None:
    page_setup("Model Performance", "Walk-forward results only: every number was computed on data the model had not seen. If a number looks too good, it is treated as a bug until proven otherwise.")

    m = table("SELECT * FROM model_metrics ORDER BY fold_end")
    p = table("SELECT module, prob, label, model_version FROM predictions WHERE label IS NOT NULL")

    if m.empty and p.empty:
        empty_state(
            "model results",
            "Models are trained and evaluated in roadmap Phase 6, after the exploratory research and the leakage tests pass. "
            "The majors module can be evaluated first (exchange history is free); the memecoin module needs 3–4 weeks of our own point-in-time collection.",
            ["Precision at the number of signals actually sent, hit rate, average win vs. average loss, profit factor, max drawdown, all after costs, per walk-forward fold and pooled",
             "Rolling precision over time, so decay is visible instead of hidden in an average",
             "A reliability (calibration) plot: when the model says 70%, does it hit ~70%?",
             "Baseline comparison: simple rules and momentum-only models next to the gradient-boosting model; the complex model only ships if it wins after costs",
             "The honest verdict per module: SHIP / DO NOT SHIP"],
        )
        return

    if not m.empty:
        for module, g in m.groupby("module"):
            st.subheader(f"{module} — metrics by walk-forward fold")
            piv = g.pivot_table(index="fold_end", columns="metric", values="value")
            st.dataframe(piv.style.format("{:.3f}"), width="stretch")
            if "precision" in piv.columns:
                fig = go.Figure(go.Scatter(x=piv.index, y=piv["precision"], mode="lines+markers", name="precision"))
                fig.update_layout(height=260, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                  margin=dict(l=10, r=10, t=10, b=10), yaxis=dict(range=[0, 1]))
                st.plotly_chart(fig, width="stretch")

    if not p.empty:
        st.subheader("Reliability: stated confidence vs. what actually happened")
        for module, g in p.groupby("module"):
            bins = np.linspace(0, 1, 11)
            g = g.assign(b=np.digitize(g["prob"], bins) - 1)
            agg = g.groupby("b").agg(conf=("prob", "mean"), hit=("label", lambda s: (s > 0).mean()), n=("label", "size")).reset_index()
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dash", color="#9AA3B5"), name="perfect"))
            fig.add_trace(go.Scatter(x=agg["conf"], y=agg["hit"], mode="lines+markers", name=module,
                                     marker=dict(size=np.clip(agg["n"] / agg["n"].max() * 25, 6, 25)), text=agg["n"], hovertemplate="conf %{x:.2f} · hit %{y:.2f} · n=%{text}"))
            fig.update_layout(height=340, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Stated confidence", yaxis_title="Observed hit rate")
            st.plotly_chart(fig, width="stretch")
