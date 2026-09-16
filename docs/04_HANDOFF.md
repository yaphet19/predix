# Handoff: exact tasks for the next session

Context: design docs 00–03, the DuckDB schema, HTTP layer, safety layer (GoPlus/RugCheck/Honeypot.is) and the 7-page Streamlit dashboard exist and run (`uv run pytest`, `predix dashboard`). Nothing else is
implemented yet. Follow the docs; if you deviate, record why in `docs/DECISIONS_LOG.md`.

## Do in this order

1. **Skeleton (Phase 0).** `uv init`, `pyproject.toml` with deps: httpx, tenacity, duckdb,
   pyarrow, pandas, numpy, lightgbm, scikit-learn, apscheduler, pydantic-settings, pyyaml,
   streamlit, plotly, feedparser, pytest, respx. Create the layout in
   `00_ROADMAP_AND_DECISIONS.md`. Implement `core/http.py` (retries, per-source token bucket,
   response cache to Parquet with `collected_at`), `core/db.py`, `core/schema.sql`,
   `core/health.py` (last success, error rate per source), `cli.py`.
2. **Connectors (Phase 1)** in the order of `01_DATA_SOURCES.md` Tier 1. Each returns typed
   rows with `collected_at`; each has a recorded-fixture test. Poll cadences: discovery feeds
   every 2 min; per-token DEX stats every 5 min for tokens < 72h old, hourly after; majors
   hourly; funding/OI every 15 min; F&G/TVL daily.
3. **Safety (Phase 2).** `safety/score.py` returns PASS/FAIL + numeric score + reasons.
   FAIL if any: honeypot, sell tax > 10%, mint or freeze authority present (Solana), LP
   unlocked and > 50% held by one wallet, top-10 holders > 60%, proxy/upgradeable contract with
   owner not renounced and hidden mint. Re-check every hour for 72h.
4. **Backfill (Phase 3).** Binance Vision monthly zips (spot 1h klines + futures metrics) for
   the majors universe; GeckoTerminal OHLCV for every pool discovered.
5. **Exploratory report (Phase 4)** answering §9 of `02_RESEARCH_DESIGN.md`, plain language.
6. **Features/labels/leakage test (Phase 5).** Write `tests/test_leakage.py` exactly as rule 1.
7. **Models + walk-forward (Phase 6).** Ladder in §6; metrics in §7; calibration in §8.
8. **Paper trading + risk (Phase 7).** Rules in `03_RISK_RULES.md`.
9. **Dashboard + alert feed + beginner guide (Phase 8). No Telegram (user decision).** Dashboard pages: Signals, Safety,
   Paper P&L vs baseline, Model accuracy over time (reliability + rolling precision),
   Data-source health, Beginner's guide (liquidity, rug pull, market cap, slippage, signals).
10. After each phase, write the plain-English summary the user asked for.

## Ask the user for (free unless noted)

- Helius API key; Etherscan API key (ETH only; Base needs paid plan, use Alchemy free tier for Base RPC); CoinGecko Demo key;
  Telegram API id/hash for Telethon (public channels only, data source not alerts); Reddit OAuth app
  id/secret. Optional later: YouTube Data key. Paid, not yet: X/Twitter Basic, Birdeye.

## Known environment facts (from probes on 2026-09-16)

- From the build container: Binance API and Bybit are geo-blocked (451/403) — use
  `data.binance.vision` static files, OKX, Bitget, Gate.io, Coinglass public. Reddit needs
  OAuth. pump.fun frontend endpoints unreliable (530/404) — do not scrape; use Jupiter
  `lite-api.jup.ag/tokens/v2/recent`, Raydium v3 pools, GeckoTerminal new pools as the launch feed.
- All Tier-1 sources returned 200 without keys. See `01_DATA_SOURCES.md`.
