# predix — advisory crypto market intelligence (memecoins + majors)

Advisory only: never holds keys, never trades. Paper-trading first. No Telegram; the dashboard is the single surface.

## Run it (beginner steps)

```bash
git clone https://github.com/yaphet19/predix && cd predix
pip install uv                      # once, if you don't have it
uv venv && uv pip install -e ".[dev]"
cp .env.example .env                # then paste your free keys into .env (never commit it)
uv run pytest                       # should say "passed"
uv run predix dashboard             # opens http://localhost:8501
```

Command line extras: `uv run predix check solana <mint>` runs the safety gate on one token;
`uv run predix health` probes every data source.

## Free public URL (optional)

Deploy on Streamlit Community Cloud, free: sign in at https://share.streamlit.io with GitHub,
"New app", pick this repo and branch, main file `src/predix/dashboard/app.py`, and paste your
keys under Advanced settings → Secrets as `HELIUS_API_KEY="..."` etc. It gives a
`https://<name>.streamlit.app` URL.

## What works today

- Market Overview: live majors, regime label, Fear & Greed, funding/open interest, memecoin trending feed.
- Token Safety Check: GoPlus + RugCheck + Honeypot.is with the project's hard rules; one token or screen the trending feed.
- Data Source Health: live probe of 22 sources plus the collector's own call log.
- Beginner's Guide.
- Signals, Paper Trading and Model Performance pages show honest empty states until models are validated.

## Docs

- `docs/00_ROADMAP_AND_DECISIONS.md` — architecture, stack, phased plan
- `docs/01_DATA_SOURCES.md` — ranked sources, live reachability, cost table
- `docs/02_RESEARCH_DESIGN.md` — labels, leakage rules, slippage, validation, calibration
- `docs/03_RISK_RULES.md` — position sizing, exits, confidence gating
- `docs/04_HANDOFF.md` — exact next tasks
