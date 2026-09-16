"""Predix dashboard entry point.  Run:  uv run streamlit run src/predix/dashboard/app.py"""
from __future__ import annotations

import streamlit as st

from predix.dashboard.views import guide, health, model, overview, paper, research, safety, signals

st.set_page_config(page_title="Predix — Crypto Intelligence", page_icon="📡", layout="wide",
                   initial_sidebar_state="expanded")

pages = {
    "Monitor": [
        st.Page(overview.render, title="Market Overview", icon="🌐", default=True),
        st.Page(signals.render, title="Signals & Alerts", icon="📡", url_path="signals"),
        st.Page(safety.render, title="Token Safety Check", icon="🛡️", url_path="safety"),
    ],
    "Track Record": [
        st.Page(paper.render, title="Paper Trading vs Baseline", icon="📈", url_path="paper"),
        st.Page(model.render, title="Model Performance", icon="🎯", url_path="model"),
        st.Page(health.render, title="Data Source Health", icon="🩺", url_path="health"),
        st.Page(research.render, title="Research & Reports", icon="🔬", url_path="research"),
    ],
    "Learn": [st.Page(guide.render, title="Beginner's Guide", icon="📘", url_path="guide")],
}

with st.sidebar:
    st.markdown("### Predix")
    st.caption("Advisory only. Holds no keys, places no trades. Paper-trading until proven.")

st.navigation(pages).run()
