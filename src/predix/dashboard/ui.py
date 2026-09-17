"""Shared dashboard helpers: styling, cached data loaders, small components."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from ..core import db

VERDICT_COLOR = {"PASS": "#2ECC71", "WARN": "#F1C40F", "FAIL": "#E74C3C",
                 "BUY-CANDIDATE": "#2ECC71", "WATCH": "#F1C40F", "AVOID": "#E74C3C"}

CSS = """
<style>
.block-container {padding-top: 1.6rem; max-width: 1400px;}
h1 {font-size: 1.7rem !important; letter-spacing: -0.01em;}
h2 {font-size: 1.25rem !important; margin-top: 1.2rem;}
h3 {font-size: 1.05rem !important;}
[data-testid="stMetricValue"] {font-size: 1.35rem;}
.px-card {border: 1px solid #2A3140; border-radius: 10px; padding: 14px 16px; background: #161B26; margin-bottom: 10px;}
.px-pill {display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: 0.78rem; font-weight: 600; color:#0E1117;}
.px-muted {color:#9AA3B5; font-size: 0.85rem;}
.px-banner {border-left: 4px solid #4F8CFF; background:#161B26; padding: 12px 16px; border-radius: 6px; margin-bottom: 14px;}
</style>
"""


def page_setup(title: str, caption: str | None = None) -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.title(title)
    if caption:
        st.caption(caption)


def pill(text: str) -> str:
    c = VERDICT_COLOR.get(text, "#9AA3B5")
    return f'<span class="px-pill" style="background:{c}">{text}</span>'


def card(html: str) -> None:
    st.markdown(f'<div class="px-card">{html}</div>', unsafe_allow_html=True)


def banner(html: str) -> None:
    st.markdown(f'<div class="px-banner">{html}</div>', unsafe_allow_html=True)


def empty_state(what: str, when: str, will_show: list[str]) -> None:
    st.info(f"**No {what} yet.** {when}")
    st.markdown("When data exists, this page shows:")
    for w in will_show:
        st.markdown(f"- {w}")


@st.cache_data(ttl=60, show_spinner=False)
def table(sql: str) -> pd.DataFrame:
    try:
        return db.query(sql)
    except Exception as e:  # DB missing/locked: show empty, never crash the page
        st.warning(f"Database read failed: {e}")
        return pd.DataFrame()


def fmt_usd(x) -> str:
    if x is None or pd.isna(x):
        return "—"
    x = float(x)
    if abs(x) >= 1e9:
        return f"${x/1e9:,.2f}B"
    if abs(x) >= 1e6:
        return f"${x/1e6:,.2f}M"
    if abs(x) >= 1e3:
        return f"${x/1e3:,.1f}K"
    if abs(x) >= 1:
        return f"${x:,.2f}"
    return f"${x:.6g}"


def fmt_pct(x, signed: bool = True) -> str:
    if x is None or pd.isna(x):
        return "—"
    return f"{float(x):+.1f}%" if signed else f"{float(x):.1f}%"
