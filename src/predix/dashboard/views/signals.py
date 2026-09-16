from __future__ import annotations

import streamlit as st

from predix.dashboard.ui import card, empty_state, page_setup, pill


def render() -> None:
    page_setup("Signals & Alerts", "Every signal carries its measured track record. BUY-CANDIDATE never means 'buy'; it means 'worth your own look, sized small'.")

    sig = st.session_state.get("_sig")
    from predix.dashboard.ui import table
    sig = table("SELECT * FROM signals WHERE expires_at IS NULL OR expires_at > now() ORDER BY created_at DESC LIMIT 200")
    alerts = table("SELECT * FROM alerts ORDER BY created_at DESC LIMIT 50")

    tab_sig, tab_alerts, tab_how = st.tabs(["Current signals", "Alert feed", "How to read a signal"])

    with tab_sig:
        if sig.empty:
            empty_state(
                "signals",
                "Signals are produced only after a model has been validated walk-forward and calibrated (Phase 6 of the roadmap). "
                "Until then the system deliberately publishes nothing, because an unmeasured signal is just an opinion.",
                ["One card per asset: action (BUY-CANDIDATE / WATCH / AVOID), calibrated confidence, the top reasons in plain language",
                 "Suggested maximum position size and the exact condition that invalidates the idea (stop / exit rule)",
                 "For memecoins: the mandatory 'why this could go to zero' line and the safety verdict",
                 "The model's measured historical precision for signals at this confidence level, so you can judge it"],
            )
        else:
            f1, f2 = st.columns(2)
            mod = f1.multiselect("Module", sorted(sig["module"].unique()), default=list(sig["module"].unique()))
            act = f2.multiselect("Action", ["BUY-CANDIDATE", "WATCH", "AVOID"], default=["BUY-CANDIDATE", "WATCH"])
            for _, r in sig[sig["module"].isin(mod) & sig["action"].isin(act)].iterrows():
                card(
                    f"{pill(r['action'])} &nbsp; <b>{r['symbol']}</b> <span class='px-muted'>{r['chain']} · {r['module']} · "
                    f"confidence {r['confidence']:.0%} · max size {r['max_position_pct']:.1f}% · model {r['model_version']}</span><br>"
                    f"<b>Why:</b> {r['reasons']}<br><b>Invalid if:</b> {r['invalidation']}"
                    + (f"<br><b>Why this could go to zero:</b> {r['zero_risk_line']}" if r.get("zero_risk_line") else "")
                )

    with tab_alerts:
        if alerts.empty:
            st.info("No alerts yet. Alerts appear here when a signal is created, a held paper position hits its exit rule, "
                    "a token's safety verdict flips, or a data source goes down.")
        else:
            st.dataframe(alerts[["created_at", "level", "title", "body"]], hide_index=True, width="stretch")

    with tab_how:
        st.markdown("""
**Action**
- `BUY-CANDIDATE` — passed every safety check, calibrated confidence above the module's threshold, and positive expected value *after* fees and slippage. Still only a candidate: you decide.
- `WATCH` — safe enough to keep an eye on, but not enough evidence (or too expensive to trade) to act.
- `AVOID` — failed a safety check, or the model thinks it is more likely to fall than rise. Safety failure overrides everything, including strong sentiment.

**Confidence** is a calibrated probability. "70%" means that, historically, about 7 in 10 signals the model gave at this level hit their profit target before their stop. The Model Performance page shows whether that is still true.

**Max position** is a ceiling in percent of your total crypto money, set by the risk rules (memecoins never above 1%, all memecoins together never above 5%).

**Invalid if** is the exit rule. If it triggers, the idea is wrong; the system marks the signal expired and, in paper trading, closes the position.
        """)
