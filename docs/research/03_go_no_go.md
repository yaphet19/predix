# Go / No-Go: can these signals be trusted with real money?

_Status 2026-09-17: **NO-GO for now, by design.** Paper trading started 2026-09-16 22:42 UTC. The decision needs at least
4 weeks, 30 closed memecoin paper trades and 15 closed majors paper trades (config/settings.yaml → paper_trading)._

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
