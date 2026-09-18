"""Predix dashboard entry point.  Run:  uv run streamlit run src/predix/dashboard/app.py"""
from __future__ import annotations

import os
import time

import streamlit as st

from predix import remote, seed
from predix.core.config import settings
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

# Streamlit Community Cloud passes keys via st.secrets; expose them as env vars so the rest of the code needs no changes.
try:
    for k, v in st.secrets.items():
        if isinstance(v, str) and k not in os.environ:
            os.environ[k] = v
except Exception:
    pass


@st.cache_resource(show_spinner=False)
def _bootstrap() -> dict:
    """First start on a fresh host (e.g. Streamlit Community Cloud): fill empty tables from the committed seed, so
    the dashboard has a year of majors history even if the cloud collector's `data` branch is unreachable."""
    try:
        return seed.load()
    except Exception as e:
        return {"error": str(e)}


@st.cache_data(ttl=60 * int(settings().get("remote_data", {}).get("refresh_min", 5)), show_spinner=False)
def _sync(_bucket: int) -> dict:
    return remote.sync()


_bootstrap()


sync_state = _sync(int(time.time() // (60 * int(settings().get("remote_data", {}).get("refresh_min", 5)))))

with st.sidebar:
    st.markdown("### Predix")
    st.caption("Advisory only. Holds no keys, places no trades. Paper-trading until proven.")
    if sync_state.get("status") == "synced":
        st.caption(f"Data synced from the cloud collector · {sync_state.get('remote', '')[:16]} UTC")
    elif sync_state.get("status", "").startswith(("failed", "no remote")):
        st.caption(f"Cloud data: {sync_state['status']}")

st.navigation(pages).run()
