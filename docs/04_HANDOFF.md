# Handoff: status and next tasks

## What exists and runs (2026-09-17)

- `predix run`: 12 scheduled jobs (discovery every 2 min on Solana/Base/Ethereum, snapshots every 5 min for tokens < 72h,
  hourly after; safety checks + hourly re-checks; majors hourly; derivatives every 15 min; F&G daily; memecoin watchlist +
  paper step every 5 min; majors signals + paper step daily 00:20 UTC; mark-to-market every 15 min; source-health alerts).
- Majors history 2023-01 → yesterday for 15 symbols (1h klines, funding, 5-min OI/long-short), Fear & Greed since 2018.
- Majors model ladder evaluated walk-forward (17 folds, 8-day embargo, isotonic calibration on prior folds only).
  Verdict: **no edge** (AUC 0.46–0.48). Majors ships as regime context + WATCH; see `docs/research/01_exploratory_majors.md`.
- Memecoin rules stage: safety gate (GoPlus/RugCheck/Honeypot.is), watchlist with "why this could go to zero", rules-baseline
  paper-traded with a liquidity-aware slippage model. No memecoin BUY-CANDIDATE until a model has a measured track record.
- Dashboard: 8 pages. Tests: 26, incl. leakage test (`tests/test_leakage.py`) and label/simulator tests.
- Seed: `data/seed/*.parquet` (`predix load-seed`) so a fresh clone has history.

## Running without a machine (added 2026-09-17)

- `predix tick` (`collector/tick.py`) is a stateless pass with per-job minimum intervals kept in `job_runs`; GitHub Actions
  runs it in a loop (`.github/workflows/collect.yml`) and keeps the whole DB as Parquet on the orphan `data` branch
  (`seed.export/load(replace=True)`, all tables incl. paper trading). Schedules only run on the default branch → merge first;
  a private repo runs out of free minutes → make it public. Secrets: HELIUS_API_KEY, COINGECKO_DEMO_KEY.
- The dashboard (`remote.sync`) pulls `manifest.json` + Parquet from the `data` branch every 5 min when the remote export is
  newer than local data (env `PREDIX_DATA_URL`, `GITHUB_TOKEN` for a private repo, `PREDIX_REMOTE_DATA=0` to disable).
- Helius holder snapshots (`connectors/helius.py`, job `holders`): 4 RPC credits/token, 60 youngest non-FAIL Solana tokens
  per run, wallets separated from program-owned accounts (pool vaults, lockers). Rules baseline now prefers this wallet-only
  top-10 and blocks on a single wallet ≥30% or top-10 rising ≥10 pts/h. Known gap: GoPlus/RugCheck top-10 used by the safety
  gate still counts pool vaults (bonding-curve tokens show "top 10 hold 100%"); only 2/1514 FAILs relied on that alone.

## LP-lock extraction bug (found and fixed 2026-09-18)

The rules baseline published 70-77 candidates an hour on 17 Sep, then stopped entirely for ~9 hours. Stage-by-stage
counting showed all 11 otherwise-qualifying tokens dying at the LP-lock gate. Cause: RugCheck nests the number at
`markets[].lp.lpLockedPct`, and `facts_solana` read `markets[].lpLockedPct` — the outer level, which is always None.
So every token looked unverifiable and the gate added on 17 Sep (lock/burn >= 50%) rejected all of them. Only 229 of
6,301 stored checks ever carried a lock figure.

Fixed in `_rugcheck_lp_locked_pct`, which also now weights each market by its base-side USD instead of taking the
best one: a token typically has a fully locked bonding curve beside a thin unlocked pool, and `max()` would call that
100% locked. Verified live: 6 of 6 sampled tokens read 100% locked where previously 0 of 6 read anything.

Lesson for the next gate: a rule that treats "could not verify" as "fails" silently shuts the pipeline down. Count
survivors per stage after adding any rule.

## GitHub Actions cadence (measured 2026-09-17/18, important)

GitHub throttles `schedule` triggers on quiet repositories. With `*/15` cron we measured **6 firings in 17 hours**
(12:35, 17:15, 20:26, 22:58, 01:06, 05:53 UTC), not 68. A 2-minute pass every 3 hours cannot observe memecoins that
are 64% dead within the hour, so the cloud dataset was being collected at a useless cadence.

Fix: each run now **loops** — `predix tick` every 5 min for `LOOP_MINUTES`, pushing state every 30 min and at the end
(`scripts/push_state.sh`, idempotent orphan-branch force-push). `LOOP_MINUTES` is chosen from the repository's own
visibility: **0 (single pass) while private**, because 2,000 free minutes/month is only ~66 min/day; **50 when
public**, where minutes are unlimited and `*/15` + a `concurrency` group yields effectively continuous collection.
So making the repository public is a data-quality requirement, not just a billing one.

## Static status page (added 2026-09-18)

`predix report` (`src/predix/report.py`) writes `data/site/index.html`: one file, no external requests, light/dark,
inline-SVG equity chart with a hover layer plus the equivalent table (the palette's light-mode contrast relief rule).
`scripts/push_state.sh` publishes on two schedules: state to `data` every cycle (the collector restores from it), and
the page alone to `site` at most every 2h (`SITE_EVERY_SEC`). They are separate because a static host rebuilds on
every push to the branch it watches and Cloudflare Pages' free tier allows 500 builds/month — pointing it at `data`
would mean ~1,440 and the site would freeze mid-month. The `site` commit is built with git plumbing (hash-object /
mktree / commit-tree) so a second orphan checkout never disturbs the working tree mid-job. Streamlit stays the
interactive surface: checking an arbitrary address and screening the live feed need a server.

## Operational notes (learned overnight 2026-09-17)

- In the Claude Code cloud container, processes started with `nohup`/`setsid` die when the assistant's turn ends; the
  harness-tracked background mode (Bash `run_in_background`) survived 3h+ between check-ins. On the user's machine, plain
  `predix run` in a terminal (or a systemd/launchd service) is the intended way.
- First 3h of paper trading the rules baseline: 5 of 13 exits were liquidity pulls (−95% to −99%). Consequences applied:
  rules candidates now require a verified LP lock/burn ≥ 50% (or a V3-style pool where locks do not apply), liquidity
  ≤ $3M (a $14M pool is not a new launch), and a 24h cooldown before re-entering a token the book just exited.

## Next tasks, in order

1. **Let the collector run 3–4 weeks.** Then `predix research` and read `02_exploratory_memecoins.md` with real horizons.
2. **Memecoin model (Phase 5–6 for memecoins).** Features from `token_snapshots` (liquidity, buy/sell ratio, holder data via
   Helius `getTokenLargestAccounts` snapshots — connector still to write), labels via `predix.labels.triple_barrier` on 5-min
   snapshots (24h, +50/−30), walk-forward by discovery week, calibration, then compare with the rules baseline's paper record.
3. ~~Helius holder snapshots~~ done (see above). Next: holder-count deltas (DAS `getTokenAccounts` is too credit-hungry;
   RugCheck's holder count at re-check time is the cheap proxy) and excluding pool vaults in the safety gate's top-10.
4. **Alchemy free tier for Base** (Etherscan free no longer covers Base): holder counts and deployer history.
5. **Social risk modifier**: Telegram public channels (Telethon, keys present; first login must be interactive on the user's
   machine), Reddit once the account can create an app. Store aggregates only (see `01_DATA_SOURCES.md`).
6. **Go/no-go report** after ≥4 weeks and the minimum trade counts in `config/settings.yaml`: `docs/research/03_go_no_go.md`.

## Keys the user has provided (in their local `.env`, never in git)
Helius, Etherscan (ETH only), CoinGecko Demo, Telegram API id/hash. Missing: Reddit (account blocked from app creation for now).
