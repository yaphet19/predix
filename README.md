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

Extras: `predix report` (writes the static status page), `predix tick` (one stateless collector pass, what the cloud runs), `predix sync` (pull the cloud data), `predix check solana <mint>` (one-off safety check), `predix health`, `predix research` (regenerates the
reports in `docs/research/`), `predix backfill 2023-01` (re-download majors history yourself instead of the seed).

## Run it with your PC off (free, ~10 minutes of clicking)

The collector and paper trader run on GitHub's servers; the dashboard runs on Streamlit Community Cloud. Nothing
depends on your machine. Both are free.

**1. Collector on GitHub Actions** (`.github/workflows/collect.yml`)

1. Merge into `main` — GitHub only runs schedules from the default branch. *(Done.)*
2. Make the repository **public** (Settings → General → Danger zone → Change visibility). This is not optional for
   useful memecoin data, for two measured reasons: GitHub throttles scheduled workflows on quiet private
   repositories (we saw ~5 firings a day instead of 96), and a private repository only gets 2,000 free Actions
   minutes a month, about 66 minutes a day, so each run has to stop after a single 2-minute pass. Memecoins die
   within the hour, so snapshots hours apart are worthless. Public repositories get unlimited minutes, and each run
   then keeps collecting on a correct 5-minute cadence for 50 minutes before handing over to the next one. Nothing
   secret is in the repository: keys live in Actions secrets.
3. Settings → Secrets and variables → Actions → New repository secret: `HELIUS_API_KEY` (holder tracking). Optional: `COINGECKO_DEMO_KEY`.
4. Actions tab → *collect* → Run workflow. From then on it runs itself and stores the whole database on the `data`
   branch (force-pushed each time, so the repository never grows).

The workflow reads how long to collect from the repository's own visibility, so step 2 is the only switch: no
edit is needed when you flip it. `Run workflow` also takes a `loop_minutes` override for a one-off long run.

**2a. Always-on status page (no login anywhere, works as soon as the repo is public)**

Every cloud run also writes `data/site/index.html` — one self-contained file with the paper-trading record, the
watchlist, holder concentration and data health. Point either host at the `data` branch and you have a public URL
that updates itself:

Point your host at the **`site`** branch, which holds `index.html` and nothing else. Not `data` — that one carries
the database and is force-pushed every 30 minutes, which would burn a month of free builds in ten days. The site
branch is published at most every two hours (`SITE_EVERY_SEC`), about 360 deploys a month.

The branch holds the page at **both** the root and in `docs/`, plus a `wrangler.jsonc`. Hosts disagree about where
to look, and a wrong guess fails with "no static files found" rather than anything you can diagnose, so it is in
both places:

- **Cloudflare, hands-off (recommended).** Add two repository secrets and the collector deploys the dashboard itself
  at the end of every cycle that republished it — no dashboard clicking, and the token never leaves GitHub:
  1. Cloudflare dashboard → My Profile → API Tokens → Create Token → **Edit Cloudflare Workers** template → Create.
  2. Copy your Account ID from the Workers & Pages overview page.
  3. GitHub → Settings → Secrets and variables → Actions → add `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.
  Leave them unset and nothing breaks; the deploy step just skips.
- **Cloudflare via the dashboard** (if you prefer clicking): Create → Connect to Git → this repo → **production branch
  `site`**, build command empty, deploy command `npx wrangler deploy`, path `/`. The committed `wrangler.jsonc`
  points Workers at `docs/`, so there is nothing else to configure.
- **Cloudflare Pages** (if your account still offers it): no deploy command and no API token — output directory
  `/` or `docs`, either works. Fewer moving parts than the Workers flow; prefer it when offered.
- **GitHub Pages** (needs the repo public): Settings → Pages → branch `site`, folder `/docs`.

The page is in a subdirectory rather than the branch root on purpose: an assets directory of `.` makes wrangler
upload its own config and cache as public files (`wrangler deploy --dry-run` reads 9 files from the root, 1 from a
folder).

**2b. Full dashboard on Streamlit Community Cloud**

1. Open the pre-filled deploy link, which carries the repository, branch and entry point already:
   <https://share.streamlit.io/deploy?repository=yaphet19%2Fpredix&branch=main&mainModule=src%2Fpredix%2Fdashboard%2Fapp.py>
   Sign in with GitHub, choose your app URL, press Deploy.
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
