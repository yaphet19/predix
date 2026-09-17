from __future__ import annotations

import pandas as pd
import streamlit as st

from predix.dashboard.ui import card, empty_state, page_setup, pill, table


def _majors(sig: pd.DataFrame) -> None:
    if sig.empty:
        empty_state("majors signals", "They appear once `predix train` has produced a validated model and the daily cycle has run.",
                    ["One card per asset with calibrated confidence, reasons, position ceiling and exit rule"])
        return
    counts = sig["action"].value_counts()
    st.markdown(f"**{counts.get('BUY-CANDIDATE', 0)} BUY-CANDIDATE · {counts.get('WATCH', 0)} WATCH · {counts.get('AVOID', 0)} AVOID** · model `{sig['model_version'].iloc[0]}` · "
                f"generated {pd.Timestamp(sig['created_at'].max()).strftime('%Y-%m-%d %H:%M')} UTC")
    for _, r in sig.iterrows():
        card(f"{pill(r['action'])} &nbsp; <b>{r['symbol']}</b> <span class='px-muted'>confidence {r['confidence']:.0%} · max position {r['max_position_pct']:.1f}% of crypto capital</span><br>"
             f"<b>Why:</b> {r['reasons']}<br><b>Invalid if:</b> {r['invalidation']}")


def _memecoins(sig: pd.DataFrame) -> None:
    if sig.empty:
        empty_state("memecoin signals", "The collector publishes a watchlist every 5 minutes from tokens discovered in the last 72 hours.", ["Safety-gated WATCH / AVOID list with the 'why this could go to zero' line"])
        return
    rules = sig[sig["reasons"].str.startswith("RULES-BASELINE")]
    watch = sig[(sig["action"] == "WATCH") & ~sig["reasons"].str.startswith("RULES-BASELINE") & ~sig["reasons"].str.startswith("Safety check pending")]
    pending = sig[sig["reasons"].str.startswith("Safety check pending")]
    avoid = sig[sig["action"] == "AVOID"]
    st.info("No memecoin is ever BUY-CANDIDATE until a model has a measured, calibrated track record (it does not yet). "
            "The rules-baseline list is paper-traded so that track record can accumulate. Treat everything here as WATCH at most.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rules-baseline candidates", len(rules)); c2.metric("Watch", len(watch)); c3.metric("Avoid", len(avoid)); c4.metric("Safety pending", len(pending))
    st.subheader("Rules-baseline candidates (paper-traded)")
    if rules.empty:
        st.caption("None right now. The rules are strict on purpose: safety PASS, liquidity ≥ $25k, under 48h old, more buys than sells in the last hour, top-10 holders < 40%, no paid boost.")
    for _, r in rules.iterrows():
        card(f"{pill('WATCH')} &nbsp; <b>{r['symbol'] or r['address'][:8]}</b> <span class='px-muted'>{r['chain']} · {r['address']} · paper size {r['max_position_pct']:.2f}%</span><br>"
             f"<b>Facts:</b> {r['reasons'].split('; ', 1)[1] if '; ' in r['reasons'] else r['reasons']}<br><b>Exit rule:</b> {r['invalidation']}<br><i>{r['zero_risk_line']}</i>")
    st.subheader("Watch (passed the gate with warnings, or failed a rule)")
    if not watch.empty:
        st.dataframe(watch[["chain", "symbol", "address", "reasons", "zero_risk_line"]], hide_index=True, width="stretch", height=300)
    st.subheader("Avoid")
    if not avoid.empty:
        st.dataframe(avoid[["chain", "symbol", "address", "reasons"]], hide_index=True, width="stretch", height=300)


def render() -> None:
    page_setup("Signals & Alerts", "Every signal carries its measured track record. BUY-CANDIDATE never means 'buy'; it means 'worth your own look, sized small'.")
    sig = table("SELECT * FROM signals WHERE expires_at > now() ORDER BY created_at DESC")
    alerts = table("SELECT * FROM alerts ORDER BY created_at DESC LIMIT 50")
    tab_mj, tab_mc, tab_alerts, tab_how = st.tabs(["Majors (BTC, ETH, SOL, top caps)", "Memecoins", "Alert feed", "How to read a signal"])
    with tab_mj:
        _majors(sig[sig["module"] == "majors"] if not sig.empty else sig)
    with tab_mc:
        _memecoins(sig[sig["module"] == "memecoin"] if not sig.empty else sig)
    with tab_alerts:
        if alerts.empty:
            st.info("No alerts yet. Alerts appear when a token's safety verdict flips to FAIL, a paper position exits, or a data source degrades.")
        else:
            st.dataframe(alerts[["created_at", "level", "title", "body"]], hide_index=True, width="stretch")
    with tab_how:
        st.markdown("""
**Action**
- `BUY-CANDIDATE` — passed every safety check, calibrated confidence above the module's threshold, and positive expected value *after* fees and slippage. Still only a candidate: you decide.
- `WATCH` — safe enough to keep an eye on, but not enough evidence (or too expensive to trade) to act.
- `AVOID` — failed a safety check, or the model thinks it is more likely to fall than rise. Safety failure overrides everything, including strong sentiment.

**Confidence** (majors) is a calibrated probability that a 7-day trade under the exit rules ends profitable after costs. "60%" means that historically about 6 in 10 out-of-sample signals at this level made money. The Model Performance page shows whether that is still true.

**Max position** is a ceiling in percent of your total crypto money, set by the risk rules (memecoins never above 1%, all memecoins together never above 5%).

**Invalid if** is the exit rule. If it triggers, the idea is wrong; the system marks the signal expired and, in paper trading, closes the position.
        """)
