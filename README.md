# predix — advisory crypto market intelligence (memecoins + majors)

Advisory only: never holds keys, never trades. Paper-trading first, honest track record on the dashboard.

## Run it (beginner steps)

```bash
git clone https://github.com/yaphet19/predix && cd predix
pip install uv                          # once
uv venv && uv pip install -e ".[dev]"
cp .env.example .env                    # paste your free keys (Helius, Etherscan, CoinGecko); never commit .env
uv run pytest                           # all tests should pass
uv run predix load-seed                 # loads committed history (majors 2023→, Fear & Greed, early memecoin data)
uv run predix train                     # walk-forward evaluation of the majors models (~2 min)
uv run predix run                       # start the collectors + paper trading; leave this running (terminal 1)
uv run predix dashboard                 # http://localhost:8501 (terminal 2)
```

`predix run` discovers new tokens every 2 minutes, snapshots them every 5, safety-checks them, publishes the memecoin
watchlist, runs the majors signal + paper-trading cycle daily at 00:20 UTC, and marks paper equity every 15 minutes.

Extras: `predix check solana <mint>` (one-off safety check), `predix health`, `predix research` (regenerates the
reports in `docs/research/`), `predix backfill 2023-01` (re-download majors history yourself instead of the seed).

## Public URL (optional)

Streamlit Community Cloud is free: https://share.streamlit.io → New app → this repo, main file
`src/predix/dashboard/app.py`, keys under Advanced settings → Secrets. Note the cloud app only shows what is in the
committed seed unless you also run `predix run` somewhere that shares its database.

## What the dashboard shows

| Page | Content |
|---|---|
| Market Overview | Live majors, regime label, Fear & Greed, funding/open interest, raw memecoin trending feed |
| Signals & Alerts | Majors BUY-CANDIDATE/WATCH/AVOID with calibrated confidence and exit rules; memecoin safety-gated watchlist with "why this could go to zero" |
| Token Safety Check | Run GoPlus + RugCheck + Honeypot.is on any token or screen the trending feed |
| Paper Trading vs Baseline | System equity vs hold-BTC and equal-weight top-10, every hypothetical trade with costs |
| Model Performance | Walk-forward metrics for rules / logit / gradient boosting, reliability plot, ship / do-not-ship verdict |
| Data Source Health | Live probe of 22 feeds and the collector's success rate |
| Research & Reports | The generated research reports and the design docs |
| Beginner's Guide | Liquidity, slippage, rug pulls, market cap, funding, how to read a signal |

## Docs

- `docs/00_ROADMAP_AND_DECISIONS.md` — architecture, stack, phased plan
- `docs/01_DATA_SOURCES.md` — ranked sources, live reachability, cost table
- `docs/02_RESEARCH_DESIGN.md` — labels, leakage rules, slippage, validation, calibration
- `docs/03_RISK_RULES.md` — position sizing, exits, confidence gating
- `docs/04_HANDOFF.md` — status and next tasks
- `docs/research/` — generated findings and the go/no-go report
