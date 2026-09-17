# Risk Layer (built into every recommendation; defaults in `config/settings.yaml`)

## Position sizing (beginner defaults, in % of total crypto capital)

| Bucket | Per-position max | Bucket cap | Notes |
|---|---|---|---|
| Memecoin | 1% (0.5% if confidence < 65%) | 5% total | Assume any single memecoin can go to zero. |
| Majors (BTC/ETH/SOL) | 10% | 60% | Sized by inverse volatility: target 1% daily portfolio vol contribution. |
| Majors (other top-50) | 5% | 25% | |
| Cash / stables | — | ≥15% always | |

Position size also shrinks with slippage: size ≤ 2% of pool liquidity, so impact stays small.

## Exit / invalidation rules (every BUY-CANDIDATE carries all that apply)

- Memecoin: hard stop −30% from entry; time stop 24h (exit if +50% not reached); **immediate
  exit** if any of: liquidity drops >40% in 1h, top holder sells >20% of supply, safety re-check
  flips to FAIL, deployer wallet transfers tokens to exchange. Take profit: sell 50% at +50%,
  trail remainder at −25% from high.
- Majors: stop −5% (or 1.5×ATR14, whichever wider, capped at −8%); time stop 7–14d; exit if
  regime flips (BTC 30d return turns negative for BTC-beta positions); scale out at +8%.

## Mandatory text on every memecoin signal

"**Why this could go to zero:**" auto-composed from the top risk facts, e.g. "Deployer still holds
12% of supply; liquidity is $31k so a $2k sell moves price ~12%; token is 6 hours old and 83% of
tokens this young lose >50% within 3 days in our data."

## Confidence gating

- BUY-CANDIDATE requires calibrated confidence ≥ 0.60 (memecoin) / ≥ 0.58 (majors) AND
  safety PASS AND after-cost expected value > 0.
- WATCH: safety PASS but confidence below threshold, or missing data.
- AVOID: safety FAIL, or confidence < 0.40, or cost-to-trade > 8%.

## Paper trading rules

- Fills at next bar open + modeled slippage; no partial fills for majors; memecoin fills capped
  at 2% of liquidity.
- Track vs. hold-BTC and equal-weight top-10 from the same start date.
- Minimum 4 weeks and ≥30 closed memecoin trades / ≥15 majors trades before go/no-go.
