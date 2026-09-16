from __future__ import annotations

from pathlib import Path

import streamlit as st

from predix.core.config import ROOT
from predix.dashboard.ui import page_setup

DOCS = ROOT / "docs"


def render() -> None:
    page_setup("Research & Reports", "Measured findings only. Every table here was computed from stored data with the code in the repo; nothing is hand-typed.")
    reports = sorted((DOCS / "research").glob("*.md")) if (DOCS / "research").exists() else []
    design = [DOCS / "02_RESEARCH_DESIGN.md", DOCS / "03_RISK_RULES.md", DOCS / "01_DATA_SOURCES.md", DOCS / "00_ROADMAP_AND_DECISIONS.md"]
    tabs = st.tabs([p.stem.replace("_", " ") for p in reports] + ["Design docs"])
    for tab, p in zip(tabs, reports):
        with tab:
            st.markdown(p.read_text())
    with tabs[-1]:
        which = st.selectbox("Document", [p.name for p in design if p.exists()])
        st.markdown((DOCS / which).read_text())
