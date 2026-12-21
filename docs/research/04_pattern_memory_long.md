# Pattern memory at 1 day, 3 days and 1 week

Measured 17 Dec 2026 with `predix memory long H DIR CUTOFF` on the cloud book (16 Sep to 16 Dec) and hourly candles
backfilled for 20,090 discovered tokens (`ohlcv-backfill.yml`).

## Setup

- **Decision:** one per token, the first time Predix saw it with at least $10k liquidity, using only what was known then.
- **Outcome:** the recorded price at the decision against the last hourly close by the horizon, net of 0.25% fees each
  way. A token that stopped trading keeps its last traded price, so rugs count as the collapse they were.
- **Dropped and counted:** tokens with no candles (about 310), no trade within 3 hours of discovery (about 205), and
  candles for the pool's other side (about 270; the recorded price is outside the hour's trading range even with
  1.5x slack). A first version checked the hour's *close* instead and wrongly dropped about 900 tokens that had moved
  more than 2x inside that hour, mostly crashes, so it hid losers.
- **Stretches:** one stretch per discovery week. Patterns are found on 8 or 9 weeks, confirmed on the next 2 and tested
  once on the last 2. The blocks are embargoed: a decision whose outcome window reaches the next block is dropped.
- **Rules:** the same as the 3-hour memory. A pattern must lean the same way in at least 80% of the weeks it appears
  in (at least 3), shift the win rate by at least 5 points with |z| ≥ 2.5, then do it again on the confirmation weeks
  with at least half the shift.

## What happened to the tokens (all decisions)

| Horizon | Tokens | Up at all | Median return | Doubled | Lost half or more |
|---|---|---|---|---|---|
| 1 day | 6,159 | 27% / 22% / 22% | −48% | 5.5% | 49% |
| 3 days | 6,128 | 22% / 16% / 17% | −80% | 4.5% | 60% |
| 1 week | 5,993 | 19% / 11% / 11% | −89% | 4.0% | 65% |

"Up at all" is given for discovery / confirmation / test weeks.

## Patterns

| Horizon | Tested | Consistent in discovery | Confirmed later | Same direction on the test weeks |
|---|---|---|---|---|
| 1 day | 242 | 41 | 22 | 16 of 17 |
| 3 days | 242 | 43 | 24 | 21 of 21 |
| 1 week | 242 | 43 | 14 | 14 of 14 |

The patterns that keep recurring:

- **Busy at discovery is bad.** The top fifth by transactions in the last hour wins 10 to 18 points less often at
  every horizon, in every week.
- **Quiet, deep and old at discovery is better.** Few transactions, low FDV relative to liquidity, more sells than
  buys, high liquidity, and older age each add 5 to 23 points, alone and in pairs.

## Does it pick winners? (test weeks, tokens never seen in training)

| Horizon | Group | Tokens | Up | Median return | Doubled | Lost half |
|---|---|---|---|---|---|---|
| 1 day | all | 395 | 22% | −45% | 5.3% | 48% |
| | memory top 10% | 47 | 28% | −7% | 6.4% | 4% |
| | memory bottom 10% | 80 | 9% | −99% | 1.2% | 85% |
| 3 days | all | 364 | 17% | −82% | 3.0% | 62% |
| | memory top 10% | 39 | 33% | −2% | 0% | 8% |
| | memory bottom 10% | 69 | 1% | −99% | 0% | 99% |
| 1 week | all | 503 | 11% | −94% | 2.0% | 74% |
| | memory top 10% | 67 | 25% | −9% | 1.5% | 27% |
| | memory bottom 10% | 71 | 0% | −99% | 0% | 100% |

As a filter for what to avoid, it is strong: the bottom tenth lost 99% at the median at every horizon. As a picker of
winners, it is not: the top tenth still lost money at the median, and it doubled no more often than the average token.
The memory score adds nothing on top of the LightGBM model trained on the same decisions (AUC 0.651 → 0.647,
0.744 → 0.748, 0.791 → 0.785 averaged over two seeds). The model already finds the same thing.

## Caveats

- The test is two weeks, 364 to 503 tokens, so each top tenth is 39 to 67 tokens.
- Collection was sparse from November (about two runs a day), so "first seen" came later in a token's life then than in
  October. Requiring agreement week by week guards against that, but does not remove it.
- Pattern features are fifths cut on the discovery weeks. `txns_per_min` and `round_trip_cost` are now skipped as exact
  re-rankings of `txns_1h` and `liq_usd`, which had made each such pattern count twice.

## Against Predix's own paper trades

The paper book's 267 memecoin trades were scored with the 1-day patterns, using features at each entry.

- **Fair part (entries from 2 Dec, the test weeks):** 31 trades. The 10 the memory would have avoided lost $144 and
  won 20%. The other 21 made $369 and won 52%. That is the right direction, on too few trades to rely on.
- **In-sample part (earlier entries, the weeks the patterns were found on):** the avoided group was 85 trades, lost
  $3,261 and held 58 of the 106 liquidity-drop exits. Not evidence, because those weeks chose the patterns.

The next fair test is live: run the filter as a separate paper strategy and compare it with the unfiltered rules.
