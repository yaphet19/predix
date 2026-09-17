# Predix: Crypto Market Intelligence — Roadmap & Architecture Decisions

Status (2026-09-17): Phases 0–8 built; Phase 9 (paper-trading weeks) running. Cloud runner: GitHub Actions `predix tick` every 15 min + Streamlit Community Cloud dashboard (README). This document is the source of truth for
any session that continues the work. Read `docs/04_HANDOFF.md` for the exact task list.

## What this is (plain language)

Two advisory modules on one shared pipeline. It never touches a wallet or places trades.

1. **Memecoin module** — finds new/trending tokens on Solana, Base, Ethereum; runs safety checks
   first; ranks the few survivors by short-term (hours to 3 days) risk-adjusted potential.
2. **Major-crypto module** — BTC, ETH, SOL and the top ~50 by market cap; days-to-weeks horizon.

Every output is one of BUY-CANDIDATE / WATCH / AVOID plus: calibrated confidence, reasons,
max position size, invalidation (exit) rule, and for memecoins a "why this could go to zero" line.

## Stack decisions (and why, briefly)

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3.11 | Every data/ML library we need; a beginner can read it. |
| Package mgmt | `uv` (already installed) | Fast, lockfile, one command setup. |
| Database | **DuckDB** (file `data/predix.duckdb`) + Parquet for raw snapshots | Zero-ops, columnar, handles tens of millions of time-series rows on a laptop. Postgres is overkill for one user. Raw API responses are also written to Parquet so we can rebuild anything and prove "no lookahead" (every row carries `collected_at`). |
| Scheduler | APScheduler in a single long-running process (`predix run`); `predix tick` for stateless runners (GitHub Actions every 15 min, state on the `data` branch) | No Airflow/cron complexity. One process, one log; or zero machines. |
| HTTP | `httpx` + `tenacity` retries + per-source token-bucket rate limiter | Respect free-tier limits; sources fail independently. |
| Models | Rules baseline → LightGBM (with monotonic constraints where sensible) → isotonic calibration | Tabular data, small-ish samples; GBMs win here. Sequence models only if they beat GBM in walk-forward. |
| Labels | Triple-barrier (see `02_RESEARCH_DESIGN.md`) | Directly answers "would a take-profit hit before a stop?" |
| Dashboard | Streamlit (`predix dashboard`) | Fastest path to a usable UI; includes a beginner's guide page. |
| Alerts | In-dashboard alert feed (no Telegram, per user) | Dashboard is the single surface; a signals log table drives an "Alerts" panel. |
| Tests | pytest + `respx` for recorded HTTP fixtures | Connectors tested offline against saved responses. |
| Config | `.env` for keys, `config/settings.yaml` for everything else | Keys never in git. |

## Key design principles baked into the architecture

- **Safety gate before prediction.** `safety.score()` runs first; a FAIL forces AVOID and the
  model is never consulted. This is enforced in code, not policy.
- **Point-in-time correctness.** Every feature is computed from rows with `collected_at <= t`.
  The feature builder takes `as_of` explicitly; tests assert that no feature changes when
  future rows are appended (the leakage test in `04_HANDOFF.md`).
- **Survivorship control.** Universe for memecoin training = *every* token that appeared in the
  discovery feeds while we were collecting, including ones that later rugged, went to zero, or
  got delisted. We never backfill a universe from "tokens that exist today".
- **Honest costs.** Memecoin backtests charge fees + a liquidity-aware slippage model
  (`02_RESEARCH_DESIGN.md`). Small-liquidity trades are penalized hard.
- **Calibration is a deliverable.** Confidence = isotonic-calibrated probability; the dashboard
  shows a reliability plot so "70%" is checkable.
- **Baseline comparison is mandatory.** Paper P&L is always shown next to "just hold BTC" and
  "equal-weight top-10".

## Phased roadmap

| Phase | Deliverable | Exit criterion |
|---|---|---|
| 0 | Repo skeleton, config, DuckDB schema, rate-limited HTTP client, health table | `uv run pytest` green; `predix health` prints source status |
| 1 | Connectors in priority order (see `01_DATA_SOURCES.md`) + scheduler | 48h of continuous collection with <2% failed calls per source |
| 2 | Safety layer (GoPlus, RugCheck, Honeypot.is, on-chain holder concentration) | Every discovered token gets a safety verdict within 2 min of discovery |
| 3 | Historical backfill for majors (Binance Vision zips, Coinbase, Kraken) and memecoin history (GeckoTerminal OHLCV for pools discovered in Phase 1; DexScreener is live-only) | ≥1 year hourly for majors; growing point-in-time memecoin dataset |
| 4 | Exploratory research report (plain language) | `docs/research/01_exploratory.md` with what preceded pumps/dumps |
| 5 | Features + triple-barrier labels + leakage tests | Leakage test passes; label distribution reported |
| 6 | Baselines → LightGBM → calibration, walk-forward eval | Metrics table incl. after-cost P&L, drawdown, reliability |
| 7 | Paper-trading simulator + risk layer | Runs daily, logs hypothetical fills with slippage |
| 8 | Streamlit dashboard with alert feed + beginner guide | Dashboard shows all required panels |
| 9 | 4–6 weeks paper trading, then go/no-go report | `docs/research/03_go_no_go.md` |

**Important honesty note:** memecoin model training needs *point-in-time* data that we collect
ourselves (Phase 1 onward). Realistically the memecoin model cannot be trained on anything
trustworthy until ~3–4 weeks of collection exist. The majors module can be researched
immediately from exchange history. Ship the majors module first; the memecoin module ships
safety-gated rules + WATCH lists first, ML later.

## Repository layout (target)

```
predix/
  config/settings.yaml        # universes, schedules, thresholds, risk limits
  .env.example                # every key, with "free/paid/optional" annotations
  src/predix/
    core/ (http.py, ratelimit.py, db.py, schema.sql, health.py, time.py)
    connectors/ (one module per source; each exposes fetch_* returning typed rows + collected_at)
    safety/ (goplus.py, rugcheck.py, honeypot.py, onchain.py, score.py)
    features/ (memecoin.py, majors.py, social.py, regime.py, builder.py)
    labels/ (triple_barrier.py)
    models/ (baselines.py, gbm.py, calibrate.py, evaluate.py, walkforward.py)
    paper/ (simulator.py, slippage.py, risk.py, baselines.py)
    signals/ (memecoin.py, majors.py, explain.py)
    alerts/feed.py            # writes alert rows the dashboard shows
    dashboard/ (app.py, pages/...)
    cli.py                    # predix run|backfill|train|paper|dashboard|health
  tests/ (fixtures/ recorded JSON; test_connectors.py; test_leakage.py; test_labels.py; ...)
  docs/ (this folder) ; docs/research/ (reports)
```
