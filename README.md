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

Extras: `predix tick` (one stateless collector pass, what the cloud runs), `predix sync` (pull the cloud data), `predix check solana <mint>` (one-off safety check), `predix health`, `predix research` (regenerates the
reports in `docs/research/`), `predix backfill 2023-01` (re-download majors history yourself instead of the seed).

## Run it with your PC off (free, ~10 minutes of clicking)

The collector and paper trader run on GitHub's servers; the dashboard runs on Streamlit Community Cloud. Nothing
depends on your machine. Both are free.

**1. Collector on GitHub Actions** (`.github/workflows/collect.yml`, every 15 minutes)

1. Merge the pull request into `main` (GitHub only runs schedules from the default branch).
2. Make the repository **public** (Settings → General → Danger zone → Change visibility). A private repo gets only
   2,000 free Actions minutes a month; this workflow needs ~8,000. Nothing secret is in the repo: keys live in Secrets.
3. Settings → Secrets and variables → Actions → New repository secret: `HELIUS_API_KEY` (holder tracking). Optional: `COINGECKO_DEMO_KEY`.
4. Actions tab → *collect* → Run workflow (once, by hand). From then on it runs itself every 15 minutes and stores the
   whole database on the `data` branch (overwritten each run, so the repo never grows).

**2. Dashboard on Streamlit Community Cloud**

1. https://share.streamlit.io → sign in with GitHub → Create app → repository `yaphet19/predix`, branch `main`,
   main file `src/predix/dashboard/app.py`. Pick any app URL, e.g. `predix-yaphet.streamlit.app`.
2. Advanced settings → Secrets (only needed if the repo stayed private): `GITHUB_TOKEN = "<fine-grained token, Contents: read>"`.
3. Deploy. The app pulls the latest data from the `data` branch every 5 minutes. Streamlit sleeps the app after a few
   days without visitors; opening the URL wakes it in ~30 seconds and the data branch keeps collecting meanwhile.

Your own machine can still run `predix run` + `predix dashboard`; whichever database is fresher wins on the dashboard.

## What the dashboard shows

| Page | Content |
|---|---|
| Market Overview | Live majors, regime label, Fear & Greed, funding/open interest, raw memecoin trending feed |
| Signals & Alerts | Majors BUY-CANDIDATE/WATCH/AVOID with calibrated confidence and exit rules; memecoin safety-gated watchlist with "why this could go to zero" |
| Token Safety Check | Run GoPlus + RugCheck + Honeypot.is on any token, screen the trending feed, Solana holder tracking (wallets vs pool vaults, 15-min history) |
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
