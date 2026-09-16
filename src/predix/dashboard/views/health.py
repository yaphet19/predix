from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import pandas as pd
import streamlit as st

from predix.dashboard.ui import page_setup, table

# (source, tier/role, url) — keyless probes only. Keyed sources appear once a key is set in .env.
PROBES = [
    ("DexScreener", "memecoin discovery + live stats", "https://api.dexscreener.com/token-profiles/latest/v1"),
    ("GeckoTerminal", "new/trending pools + OHLCV history", "https://api.geckoterminal.com/api/v2/networks/solana/trending_pools"),
    ("GoPlus Security", "token safety (Solana, Base, ETH)", "https://api.gopluslabs.io/api/v1/supported_chains"),
    ("RugCheck", "Solana safety", "https://api.rugcheck.xyz/v1/stats/recent"),
    ("Honeypot.is", "EVM honeypot simulation", "https://api.honeypot.is/v2/IsHoneypot?address=0xdac17f958d2ee523a2206206994597c13d831ec7&chainID=1"),
    ("Coinbase Exchange", "majors spot candles", "https://api.exchange.coinbase.com/products/BTC-USD/ticker"),
    ("Kraken", "majors spot candles (cross-check)", "https://api.kraken.com/0/public/Time"),
    ("Binance Vision", "historical klines + futures metrics (static files)", "https://data.binance.vision/?prefix=data/spot/daily/klines/BTCUSDT/1h/"),
    ("OKX", "funding / open interest", "https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP"),
    ("Bitget", "funding (backup)", "https://api.bitget.com/api/v2/mix/market/current-fund-rate?symbol=BTCUSDT&productType=USDT-FUTURES"),
    ("Gate.io", "funding (backup)", "https://api.gateio.ws/api/v4/futures/usdt/contracts/BTC_USDT"),
    ("Coinglass public", "aggregated funding", "https://open-api.coinglass.com/public/v2/funding"),
    ("Fear & Greed", "sentiment regime", "https://api.alternative.me/fng/"),
    ("DefiLlama", "TVL", "https://api.llama.fi/v2/chains"),
    ("CoinGecko", "top-50 universe, market caps", "https://api.coingecko.com/api/v3/ping"),
    ("Jupiter", "recent Solana tokens, prices", "https://lite-api.jup.ag/tokens/v2/recent"),
    ("Raydium", "new Solana pools", "https://api-v3.raydium.io/main/version"),
    ("Solana RPC (public)", "on-chain fallback", "https://api.mainnet-beta.solana.com"),
    ("Etherscan v2", "Base/ETH on-chain (key needed for real use)", "https://api.etherscan.io/v2/api?chainid=1&module=proxy&action=eth_blockNumber"),
    ("CoinDesk RSS", "news", "https://feeds.feedburner.com/CoinDesk"),
    ("Decrypt RSS", "news", "https://decrypt.co/feed"),
    ("The Block RSS", "news", "https://www.theblock.co/rss.xml"),
]


def _probe(row):
    name, role, url = row
    t0 = time.perf_counter()
    from predix.core.config import key
    headers = {"User-Agent": "predix-research/0.1"}
    if name == "CoinGecko" and key("COINGECKO_DEMO_KEY"):
        headers["x-cg-demo-api-key"] = key("COINGECKO_DEMO_KEY")
    if name == "Etherscan v2" and key("ETHERSCAN_API_KEY"):
        url += "&apikey=" + key("ETHERSCAN_API_KEY")
    try:
        with httpx.Client(timeout=12, headers=headers) as c:
            r = c.get(url) if not url.endswith("solana.com") else c.post(url, json={"jsonrpc": "2.0", "id": 1, "method": "getHealth"})
        ok = r.status_code < 400
        return dict(source=name, role=role, status="UP" if ok else "DOWN", http=r.status_code, latency_ms=round((time.perf_counter() - t0) * 1000), note="" if ok else r.text[:80])
    except Exception as e:
        return dict(source=name, role=role, status="DOWN", http=None, latency_ms=round((time.perf_counter() - t0) * 1000), note=type(e).__name__)


@st.cache_data(ttl=120, show_spinner=False)
def _probe_all() -> pd.DataFrame:
    with ThreadPoolExecutor(max_workers=8) as ex:
        return pd.DataFrame(list(ex.map(_probe, PROBES)))


def render() -> None:
    page_setup("Data Source Health", "Which feeds are working right now, and the collector's own success rate over the last 24 hours.")

    with st.spinner("Probing sources…"):
        live = _probe_all()
    up = int((live["status"] == "UP").sum())
    c1, c2, c3 = st.columns(3)
    c1.metric("Sources up", f"{up} / {len(live)}")
    c2.metric("Median latency", f"{int(live['latency_ms'].median())} ms")
    c3.metric("Down", int((live["status"] == "DOWN").sum()))
    if up < len(live):
        st.warning("Down sources: " + ", ".join(live.loc[live["status"] == "DOWN", "source"]) +
                   ". 403/451 usually means geo-blocking or an auth requirement from where this dashboard is running, not that the source is dead.")

    st.subheader("Live probe (keyless endpoints)")
    st.dataframe(live.style.map(lambda v: "color:#2ECC71;font-weight:600" if v == "UP" else ("color:#E74C3C;font-weight:600" if v == "DOWN" else ""), subset=["status"]),
                 hide_index=True, width="stretch", height=560)

    st.subheader("Collector success rate, last 24h (from the system's own call log)")
    h = table("""SELECT source, COUNT(*) AS calls, AVG(CASE WHEN ok THEN 1 ELSE 0 END) AS success_rate,
                        AVG(latency_ms) AS avg_latency_ms, MAX(checked_at) AS last_call,
                        MAX(CASE WHEN ok THEN checked_at END) AS last_success
                 FROM source_health WHERE checked_at > now() - INTERVAL 24 HOUR GROUP BY source ORDER BY success_rate, calls DESC""")
    if h.empty:
        st.info("No collector calls logged in the last 24h. This fills in once the scheduled collector (`predix run`) is running; "
                "the Market Overview and Safety pages also log their calls here.")
    else:
        st.dataframe(h, hide_index=True, width="stretch",
                     column_config={"success_rate": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=1),
                                    "avg_latency_ms": st.column_config.NumberColumn(format="%.0f")})
