from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from predix.core.config import settings
from predix.dashboard.ui import empty_state, page_setup, table


def render() -> None:
    page_setup("Paper Trading vs Baseline", "Hypothetical results with fees and slippage charged. The only question that matters: is it beating just holding BTC?")

    eq = table("SELECT ts, strategy, equity FROM paper_equity ORDER BY ts")
    trades = table("SELECT * FROM paper_trades ORDER BY entry_time DESC")
    pt = settings()["paper_trading"]

    if eq.empty:
        empty_state(
            "paper-trading history",
            f"Paper trading starts once the first validated model exists (roadmap Phase 7). The go/no-go decision needs at least "
            f"{pt['min_weeks']} weeks, {pt['min_memecoin_trades']} closed memecoin trades and {pt['min_majors_trades']} closed majors trades.",
            ["Equity curves for the system, for 'hold BTC' and for 'equal-weight top 10', all from the same start date and starting capital",
             "Total return, max drawdown, win rate, average win vs. average loss, profit factor, after fees and modeled slippage",
             "Every hypothetical trade with its entry, exit, exit reason (stop / target / time / safety flip) and cost",
             "A plain verdict: AHEAD / BEHIND the baseline, and by how much"],
        )
        return

    eq["ts"] = pd.to_datetime(eq["ts"]).dt.floor("min")
    piv = eq.groupby(["ts", "strategy"])["equity"].last().unstack().ffill().bfill()
    start = piv.apply(lambda c: c.dropna().iloc[0])
    st.caption(f"Paper trading since {piv.index.min():%Y-%m-%d %H:%M} UTC · start capital $10,000 per strategy · {len(piv)} equity marks")
    ret = (piv.iloc[-1] / start - 1) * 100
    dd = ((piv / piv.cummax()) - 1).min() * 100
    cols = st.columns(len(piv.columns))
    for c, s in zip(cols, piv.columns):
        c.metric(s, f"{ret[s]:+.1f}%", f"max DD {dd[s]:.1f}%", delta_color="off")
    if "system" in piv.columns and "hold_btc" in piv.columns:
        diff = ret["system"] - ret["hold_btc"]
        (st.success if diff > 0 else st.error)(f"System is **{'AHEAD' if diff > 0 else 'BEHIND'}** hold-BTC by {abs(diff):.1f} percentage points over this period.")

    fig = go.Figure()
    for s in piv.columns:
        fig.add_trace(go.Scatter(x=piv.index, y=piv[s] / start[s] * 100, name=s))
    fig.update_layout(height=380, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Equity (start = 100)")
    st.plotly_chart(fig, width="stretch")

    if not trades.empty:
        closed = trades.dropna(subset=["exit_time"])
        if not closed.empty:
            wins = closed[closed["pnl_usd"] > 0]
            losses = closed[closed["pnl_usd"] <= 0]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Closed trades", len(closed))
            c2.metric("Win rate", f"{len(wins) / len(closed):.0%}")
            c3.metric("Avg win / avg loss", f"${wins['pnl_usd'].mean():,.0f} / ${losses['pnl_usd'].mean():,.0f}" if len(wins) and len(losses) else "—")
            c4.metric("Costs paid", f"${(closed['fees_usd'] + closed['slippage_usd']).sum():,.0f}")
        st.dataframe(trades, hide_index=True, width="stretch", height=400)
