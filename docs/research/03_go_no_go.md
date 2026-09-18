# Go / No-Go: can these signals be trusted with real money?

_Status 2026-09-18: **NO-GO.** Paper trading started 2026-09-16 22:42 UTC. The decision needs at least 4 weeks,
30 closed memecoin paper trades and 15 closed majors paper trades (config/settings.yaml → paper_trading). The
trade count is now met; the 4 weeks are not, and the record so far is losing._

## Running log (updated as evidence arrives — written before we know how it ends)

**2026-09-18, 30 closed memecoin trades, net −$258. Equity $9,670 against $10,043 for simply holding Bitcoin.**
The rules baseline is behind the baseline it exists to beat.

Two things happened today that the final report must not gloss over.

*A nine-hour outage of our own making.* The liquidity-lock gate added on 17 Sep read RugCheck's lock percentage from
the wrong nesting level, so the value was always empty and the gate rejected every token as "unverifiable". Candidates
went from ~75 an hour to zero for nine hours before anyone noticed. Trades either side of that gap are not one
continuous sample, and the report must say so rather than pooling them.

*The gate, once working, did its job.* Before the fix, 6 of 25 exits were liquidity pulls costing $562 — the worst
category in the book. After it, across the first 5 exits, there were none.

*But the entries look bad.* All 5 post-fix exits were ordinary 30% stops, for −$190. No take-profit, no trailing stop.
Five trades is far too few to conclude anything, and the honest response is to keep collecting rather than to adjust
thresholds until the recent sample looks better — tuning entry rules on five trades is how a backtest gets
manufactured. Revisit at 20+ post-fix trades. If the pattern holds, the finding is that this entry rule selects
losers, and that belongs in this report as a result, not as a bug to fix.

## What we already know (does not need to wait)

| Module | Evidence so far | Implication |
|---|---|---|
| Majors, 7-day horizon | Walk-forward 2024–2026, 15 coins: rules AUC 0.46, momentum-logit 0.47, LightGBM 0.48. Top-20% most confident predictions were *less* profitable than a random day. Hold-BTC beat every rule. | **Do not use majors BUY-CANDIDATE signals for money.** Use the regime label and WATCH list as context only. |
| Memecoins, safety gate | 31 of the first 40 trending tokens failed a hard safety rule (mint authority, thin liquidity, concentration). | The gate is doing real work; AVOID verdicts are trustworthy in the sense that they block obvious traps. |
| Memecoins, upside | No model yet; rules baseline paper-traded from tonight. | Nothing to trust yet. |

## What the dashboard must show before this becomes GO for a *small* amount

1. Paper Trading page: `system_majors` or `memecoin_rules` ahead of `hold_btc` **after costs** over ≥4 weeks, with max drawdown
   no worse than hold-BTC's.
2. Model Performance page: reliability plot on the diagonal (stated 60% ≈ observed 60%) and precision of signals above the base rate
   in most folds, not just one.
3. At least the minimum closed-trade counts above, and no safety-verdict flip on a token the system had marked WATCH.

Until all three hold, the answer is no, and the dashboard says so.
