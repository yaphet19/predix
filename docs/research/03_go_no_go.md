# Go / No-Go: can these signals be trusted with real money?

_Status 2026-09-18: **NO-GO.** Paper trading started 2026-09-16 22:42 UTC. The decision needs at least 4 weeks,
30 closed memecoin paper trades and 15 closed majors paper trades (config/settings.yaml → paper_trading). The
trade count is now met; the 4 weeks are not, and the record so far is losing._

## Running log (updated as evidence arrives — written before we know how it ends)

**2026-09-20, 08:20 UTC. VERDICT ON THE ENTRY RULE: it selects losers. The number needed was 20 post-fix trades;
there are now 21, and they are decisive.**

Post-LP-fix sample, entries after 2026-09-18 10:20, from the dense 5-minute record:

| Measure | Value |
|---|---|
| Exits | 21 |
| Win rate | **24%** (5 win / 16 lose) |
| Average win | +$21.33 |
| Average loss | −$43.93 |
| Profit factor | **0.15** |
| Expectancy | **−$28.39 per trade** |
| Net | −$596 |

This is not a marginal result that more data might rescue. The rule wins one trade in four, and when it wins it makes
half what it loses when it loses. A profit factor of 0.15 means $6.67 lost for every $1 won. On roughly $100
positions an expectancy of −$28 is **losing 28% of the stake on every trade taken**.

A second, independent book run in the cloud on sparser data agrees: 7 exits, 14% win rate, profit factor 0.25,
expectancy −$56.90. Two samples, different sampling rates, same direction.

**So the rules baseline is not a floor for a model to beat — it is a hole.** That is a useful thing to have
established in three days rather than three months, and it is exactly what a baseline is for. A model that merely
matches this rule would lose money steadily; the bar for shipping anything is now clearly "beat doing nothing",
not "beat the rules baseline".

What the rule gets wrong is visible in the exit mix: 13 of 21 exits are ordinary 30% stops. It is not being
ambushed by rugs; it is buying tokens that simply go down. Liquidity, age, buy/sell ratio, holder concentration and
a verified lock describe a token that is *not an obvious scam*. They say nothing about whether it will rise. The
gate and the entry rule were doing the same job, and only one of them was needed.

No thresholds were touched to produce this number, across four days and two rule changes that were deliberately
declined. The verdict stands on the rule as written.

**2026-09-20. Measured cost of running the collector on a private repository.**

The cloud collector ran unattended overnight on GitHub's own schedule — four scheduled runs, no manual triggers,
which is the "works with the laptop off" requirement genuinely met. But comparing the two books shows what the
single-pass-per-run limit costs:

| | Cloud (private repo) | Local (continuous) |
|---|---|---|
| Token snapshots | 133,111 | 3,481,327 |
| Holder snapshots | **0** | 11,930 |
| Post-fix exits that were liquidity collapses | **5 of 7** | 3 of 21 |

Two consequences worth naming. The holder tracking collects nothing in the cloud because `HELIUS_API_KEY` is not set
as a repository secret. And with 26× sparser sampling the cloud book's losses are dominated by liquidity collapses
rather than stops, because a collapse seen late is exited late and at a worse price. Sampling cadence is not a
cosmetic detail; it changes which failure mode the book experiences.

**2026-09-19, 02:40 UTC. Correction: most of what this system calls a "rug" is not a rug, and no liquidity lock
could have prevented it.**

A second liquidity-pull exit arrived, and it breaks yesterday's explanation. SpaceX: entered at $123k liquidity,
exited 25 minutes later at −$95. It had passed safety 100/100 with `lp_locked_pct = 100` **and
`lp_bonding_curve_pct = 0`** — a genuinely locked pool, not a bonding curve, so the 18 Sep explanation does not apply.

The snapshots say what happened:

| 5-minute snapshot | Liquidity | Price | Sells (1h) |
|---|---|---|---|
| 02:10 | $129,280 | 0.00215 | 5,147 |
| 02:20 | $144,958 | 0.00270 | 8,302 |
| 02:25 | $2,009 | 0.00000199 | 11,462 |

Price fell **99.9%** in the same window liquidity fell **98.5%**, while sells outran buys by roughly three to one.
Nobody withdrew the liquidity — they could not, it was locked. Holders sold into the pool until the quote side was
drained. The pool's dollar value collapsed through ordinary trading.

So the `liquidity_drop` exit conflates two different events:

- **LP removal** — the classic rug, which a lock genuinely prevents.
- **A dump** — a sell-off that empties the quote side, which a lock does nothing about.

This matters for three earlier claims in this log, all of which were too generous:

1. "Zero rug exits since the gate started working" was measuring a category that is mostly not rugs.
2. The gate's apparent success across 15 exits was weaker still than the 18 Sep entry already conceded.
3. A liquidity lock is close to worthless as a *loss* prevention on this universe. It prevents one failure mode and
   leaves the more common one untouched.

What the exits are actually doing is catching catastrophic dumps quickly — −$48 and −$95 against position sizes near
$100, rather than total losses. That is worth something, but it is an exit-rule result, not a safety-gate result, and
the two were being credited to the wrong place.

Action: none to the rules, again deliberately. When the memecoin model is trained, `liquidity_drop` exits must be
split by whether price fell with liquidity (a dump) or held while liquidity vanished (a true removal), because they
have different predictors and only the second is a safety-gate problem.

**2026-09-18, 22:30 UTC. "Liquidity locked" does not mean what the number implies, and the first post-fix rug says so.**

After 15 clean exits the liquidity-pull category reappeared: FOMO, entered at $67k liquidity, exited 15 minutes later
at −$48 when liquidity went $85,878 → $2,022. It had passed safety with a score of **100/100 and
`lp_locked_pct = 100`.**

The lock reading was not wrong. The token's depth was in a pump.fun bonding curve, and a bonding curve always reports
100% locked, because nobody *can* withdraw it — the curve holds it until the token graduates. That is not the
protection the number sounds like. The money still left; it left by graduating rather than by a withdrawal. Checking
the token afterwards: two pairs, the bonding curve drained to $0 and the graduated pool holding $2,053 of the
original $85k.

Two things follow, and the second matters more than the first.

1. The gate's 50% lock threshold is **trivially satisfied by every pump.fun token**, which is most of the universe.
   The 15 clean exits that preceded this were therefore weaker evidence for the gate than they appeared.
2. The exit rule did its job. −$48 on a 97% liquidity collapse, against the −$95 to −$99 wipeouts of 17 Sep. Whatever
   the entry gate misses, the liquidity-drop exit is catching.

Recorded rather than fixed, deliberately. `lp_bonding_curve_pct` is now captured alongside `lp_locked_pct` so the two
cases can be told apart in analysis, but **no threshold was changed**: altering the entry rule mid-sample would make
the record before and after incomparable, and this is the second time in two days that a rule changed under the
book. Revisit when the post-fix sample is large enough to judge, and treat "locked" and "locked because it is a
bonding curve" as different features when the memecoin model is trained.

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

### 2026-09-20 — the memecoin model's first honest number, and the filter that faked the first one

Built the memecoin feature set and a walk-forward evaluation. The first result was **AUC 0.75 and +26% per
6-hour trade at 81% precision**. That is not a believable memecoin result, so it got taken apart before it got
written down. Three things were wrong, in increasing order of seriousness.

**1. The linear model was dying silently, not losing.** `logit` reported "no evaluable folds" on every fold.
Cause: `lp_bonding_curve_pct` did not exist before 18 Sep, so it is entirely missing inside the early training
windows; `nanmedian` of an all-NaN column is NaN, which propagates through the scaler and makes the fit raise.
Fixed by imputing a fully-absent training column to zero. Worth noting because "no evaluable folds" reads like a
data verdict and was actually a bug.

**2. I guessed the wrong cause of the high AUC, and the measurement said so.** My hypothesis was that the model
was memorising individual tokens: the address is excluded from the features, but liquidity, FDV/liquidity, age
and holder concentration barely move over hours and together fingerprint a token, and 66% of test rows belonged
to a token that was also in training. Scoring unseen tokens separately should then have *lowered* the AUC. It
raised it (0.746 → 0.814). The hypothesis was wrong. The split is kept anyway — it is the right thing to
measure, and `report()` now prints both columns — but it was not the explanation.

**3. The real cause: the liquidity floor was deleting every rug before labelling.** `features/memecoin.py`
filtered snapshots to `liquidity_usd >= $10,000` and *then* labelled the survivors. Measured consequence:

| | |
|---|---|
| tokens that ever crossed the $10k floor | 3,379 |
| ...whose last observation is below it (liquidity collapsed) | **1,680 (50%)** |
| median price move after the last above-floor sample | **−91.8%** |
| share of those that fell more than 50% | 67% |

So half of all tradeable tokens ended by collapsing, and every one of those collapses was filtered out of the
price series the barrier window was watching. The model was scored on survivors only — the textbook
survivorship bias that `docs/02_RESEARCH_DESIGN.md` forbids, built in by a filter that looked like a sensible
tradeability rule. Fixed: features and labels now run over the full price path, and the liquidity floor only
marks which rows are eligible *entries*. Labelled tokens went 1,428 → 2,694 and every return fell.

**What is left after the fix.** Two hypotheses were tested and rejected rather than assumed: the nominal 6-hour
window really is ~6 hours of wall clock (median 6.08h, 12% run over 9h), so row-lags are not secretly longer
horizons; and the nulls behave (labels shuffled in training collapse to AUC 0.457 and +1.0% per trade, random
picks return +3.4% against the model's +14.1%, and the best 5 trades are only 9% of total return, so it is not
one lucky token).

| scoring | AUC | base | prec@10% | ret all | ret@10% |
|---|---|---|---|---|---|
| lgbm, every test row | 0.734 | 26.5% | 47.9% | −1.30% | +0.66% |
| lgbm, unseen tokens only | 0.791 | 20.9% | 46.8% | −0.80% | +3.01% |
| **lgbm, one decision per unseen token** | **0.747** | 35.1% | 64.9% | +3.60% | **+15.09%** |
| logit, one decision per unseen token | 0.490 | 35.1% | 37.7% | +3.60% | −0.61% |

The bottom two rows are the only ones that describe what the system would actually do: the book enters a token
once, at the first moment it qualifies, so a token's ~200 rows in a test window are one call repeated, not 200
independent observations. Counting rows overstates the evidence by roughly two orders of magnitude. The real
sample is **1,882 decisions, of which 188 taken**. The linear model has no decision-level edge at all (AUC
0.490); only the gradient-boosted one does.

**Verdict: do not ship a signal from this.** Not because the number is bad — it survived every check above —
but because 188 decisions over 58 hours is one market regime, and the two largest errors found today were both
invisible until someone went looking for them. The rules baseline stays the published thing. Re-run
`predix train-memecoin` when there are weeks of collection rather than days, and treat a result that looks this
good as a bug report until it survives that.

### 2026-09-20 (later) — is the memecoin model's confidence a probability, or only a ranking?

The walk-forward says the model ranks unseen tokens well above chance. Ranking well and being right about "65%"
are different claims, and only the second can size a position — the Guide on the dashboard promises a confidence
number that is *checkable*, so it had to be checked. `predix calibrate-memecoin` does it, at decision grain, with
isotonic fitted on a later embargoed slice of each training fold and never on the test fold.

1,986 decisions over 4 folds, base rate 34.4%:

| | Brier | calibration error |
|---|---|---|
| always predict the base rate | 0.2256 | — |
| **raw model** | **0.1904** | **3.9%** |
| isotonic-calibrated | 0.2017 | 4.8% |

**Two findings, one of them the opposite of what the calibration step was added to do.**

*Isotonic made it worse.* Brier rose from 0.1904 to 0.2017 and calibration error from 3.9% to 4.8%. The
calibration slice is small enough that the calibrator overfits it, and it compresses exactly the range it was
meant to correct: the raw model spans 3.4%–67.3%, the calibrated one only 8.1%–56.7%. So the calibration layer
does not get added. The raw probabilities are already the better ones, and they beat always predicting the base
rate, which is the minimum bar for a number claiming to be a probability at all.

*The most confident bin overstates by 9 points.* Raw reliability, equal-count bins:

| n | says | happened | gap |
|---|---|---|---|
| 395 | 3.4% | 5.6% | +2.2% |
| 399 | 23.0% | 22.3% | −0.7% |
| 398 | 39.9% | 36.7% | −3.2% |
| 396 | 53.5% | 49.0% | −4.5% |
| 398 | **67.3%** | **58.3%** | **−9.0%** |

The error is not random: it grows monotonically with confidence, so the model is most wrong exactly where a
position size would be read off it. Anything that eventually sizes from this must size off the observed column,
not the stated one. That is also the shape one expects from too little data rather than from a broken model, so
it is worth re-measuring rather than correcting by hand — hand-fitting a shrink factor to five bins would be
tuning a threshold to the test set, which this project does not do.

Neither finding changes the verdict: still not shipping a signal.

### 2026-09-20 (later still) — the 6h horizon was never justified, and a confounded test nearly said so wrongly

Every memecoin result so far used a 6-hour horizon. That number was picked at the start because the median token
had about that much collected history, and it was never tested. An untested choice sitting under every headline
number is the kind of thing that quietly does the work the model gets credited for, so it got measured.

**The first measurement was confounded, and looked conclusive.** Running `train-memecoin` at 3h, 6h and 12h in
sequence gave decision-level AUCs of 0.730, 0.737 and 0.735 — flat, suggesting horizon does not matter. It was an
artifact: collection kept growing between runs, so the three saw spans of 84.8h, 63.4h and 57.0h. Different data,
not different horizons.

**Redone on one frozen frame** (3,824,070 rows, 19,788 tokens, 87.9h span; features built once, three label sets
cut from it, identical fold edges taken from the frozen span rather than each label set's own — otherwise a
horizon that labels fewer rows also gets different test windows, which reintroduces the same confound somewhere
harder to see):

| horizon | decisions | base | AUC | prec@10% | ret@10% | ret all |
|---|---|---|---|---|---|---|
| **3h** | 1,839 | 39.4% | **0.734** | **73.4%** | **+22.04%** | +6.74% |
| 6h | 1,294 | 36.5% | 0.704 | 54.6% | +12.46% | +4.33% |
| 12h | 1,008 | 34.7% | 0.681 | 46.5% | +2.47% | +1.49% |

The flat AUC was the artifact. Cleanly measured, every metric decays monotonically as the horizon lengthens, and
the shortest horizon dominates on all of them. The honest reading is that the model sees a few hours ahead and
little beyond that — which is what one would expect of features built from 5-minute momentum, flow and liquidity.

**The horizon is NOT being changed to 3h on the strength of this.** That would be picking a hyperparameter using
the same data the result is reported on, which is the test-set tuning this project refuses everywhere else; the
number would then be a selection artifact rather than a measurement. It also remains partly confounded: a longer
horizon needs more trailing samples per token, so 12h is scored on 1,008 decisions against 3h's 1,839, and not the
same tokens. Recorded as a pre-registration instead — when the span passes ~100h, re-run all three on a fresh
frozen frame, and only if 3h still dominates on data that did not inform this note does the default move.

Verdict unchanged: still not shipping a signal.

### 2026-09-20 (evening) — what the memecoin model is actually ranking on, and how much of an ablation is noise

The walk-forward says the model ranks unseen tokens above chance. It does not say what it ranks *on*, and one
specific answer would make the number worthless: if AGE alone carried it, the model would have learned "tokens
the discovery feed just found tend to pump" — a fact about the feed's timing rather than about any token, which
scores well and is worth nothing because every other participant sees it for free. `scripts/feature_ablation.py`
settles it by measuring each group twice, dropped and alone. Both are needed: a group redundant with another
looks useless when dropped while carrying the result by itself.

It got run twice, six minutes apart, on frames of 83.6h and 83.7h. **That accident is the most useful part of
the result**, because it measures the run-to-run noise that a single ablation table silently hides.

| group | feats | delta dropped, run 1 | run 2 | alone, run 1 | run 2 |
|---|---|---|---|---|---|
| PRICE | 7 | +0.021 | +0.007 | 0.611 | 0.605 |
| FLOW | 6 | **−0.030** | **−0.041** | **0.676** | **0.671** |
| LIQUIDITY | 6 | −0.011 | **−0.026** | **0.675** | **0.672** |
| AGE | 3 | +0.005 | **−0.009** | 0.617 | 0.605 |
| SAFETY | 7 | +0.011 | +0.001 | 0.591 | 0.579 |
| HOLDERS | 5 | +0.015 | +0.004 | **0.491** | **0.494** |

Baselines: 0.695 (run 1), 0.701 (run 2).

**A correction to how the first run was read.** On run 1 alone the obvious summary was "four of six groups
improve the model when dropped, so the feature set is overfitting". Run 2 does not support it: only three
improve, AGE flips sign, and PRICE's delta shrinks by two thirds. The between-run spread is about ±0.02, which is
the same size as nearly every delta in the table. Most of this table is noise, and one run of it would have been
written up as if it were signal.

**What survives both runs:**

*The AGE worry was wrong.* AGE alone scores 0.617 and 0.605 against baselines near 0.70. The model is not simply
replaying the discovery feed's clock. (This is the second hypothesis of this kind to be rejected by measurement —
token memorisation was the first. Both were plausible, both were wrong, and neither of the two real problems found
so far, survivorship and a confounded horizon test, was one I predicted.)

*FLOW and LIQUIDITY carry the model.* They are the only groups whose removal consistently costs AUC, and each on
its own (~0.67) nearly reproduces the full 34-feature model. What has been learned is buy/sell imbalance and
liquidity dynamics — not price momentum (PRICE alone ~0.61), not the safety verdict (~0.58).

*Holder features are exactly chance.* HOLDERS alone: 0.491 and 0.494, twice. Five features contributing nothing,
which is unsurprising given they are ~85% missing — holder collection began on 17 Sep and covers Solana only.
They are carried through the pipeline as though they inform it, and they do not.

**Reduced feature sets score higher, and are NOT being adopted.** FLOW+LIQUIDITY (12 features) reaches 0.715 and
FLOW+LIQUIDITY+PRICE (19) reaches 0.727, against the 34-feature baseline's 0.701. But 0.727 − 0.701 = 0.026, only
just outside the ±0.02 noise this same experiment measured, and picking the feature set that scores best on the
data the result is reported on is the test-set tuning refused for the horizon. Pre-registered, same as the
horizon: re-measure on a fresh frozen frame past ~100h, and prune only what still looks dead on data that did not
inform this note. HOLDERS is the strongest candidate — chance in both runs — but even that waits.

Verdict unchanged: still not shipping a signal.

### 2026-09-20 (evening) — the liquidity_drop losses are collapses, not slow reactions

The book's losses are dominated by `liquidity_drop` exits, and that one label hides two failures with opposite
remedies. If a fine price existed between the previous snapshot and the one that fired the exit, the problem is
sampling and it is fixable. If the pool emptied with no good price to leave at, the problem is the entry rule and
reacting faster saves nothing. `scripts/exit_latency.py` separates them by replaying each exit against the
token's own dense price path.

Six of the fourteen `liquidity_drop` exits have a replayable path (net −$560.3 of them). The other eight could not
be resolved to an address or held fewer than three snapshots, so this is a small and possibly unrepresentative
slice — stated up front rather than buried.

| token | P&L | snaps | held | gap before exit | move on that last leg | exit vs best price held |
|---|---|---|---|---|---|---|
| wifout | −73.80 | 4 | 0.33h | 10.0 min | −72.9% | −74.6% |
| XLife | −98.37 | 5 | 0.42h | 9.9 min | −98.1% | −98.5% |
| ZEC | −97.00 | 20 | 1.64h | 9.9 min | −100.0% | −100.0% |
| PRISMCAT | −98.03 | 13 | 0.97h | 2.5 min | −0.5% | −99.7% |
| MEWZ | −96.62 | 14 | 1.06h | 2.2 min | −0.9% | −1.9% |
| ECTF | −96.49 | 75 | 6.33h | 9.2 min | −100.0% | −100.0% |

**Latency is not the story.** Five of six exited more than 50% below the best price available while holding, but
none of those had a sampling gap wider than 10 minutes. Three of them (wifout, XLife, ZEC, plus ECTF) fell between
73% and 100% *inside a single ~10-minute gap* — there was no price to react to, because the collapse happened
entirely between two samples. Sampling faster would not have rescued these trades; the pool was gone.

**Two of them are a different failure, and neither is timing.** MEWZ exited within 1.9% of the best price it ever
saw and still lost $96.62 — the trade never went anywhere and the entry was simply wrong. PRISMCAT is the
interesting one: its price moved −0.5% on the final leg but the exit landed 99.7% below the best price seen, so
the collapse happened well earlier in the hold and the position was carried all the way down before the liquidity
trigger fired. That is a gap between the price rule and the liquidity rule, not a sampling defect.

**One operational finding, unrelated to the question asked.** The median gap before these exits was 9.5 minutes
against a nominal 5-minute cadence, and the maximum was 10.0. The collector is sampling these tokens at roughly
half its intended rate. That does not explain the losses above, but it is worth knowing, and it was invisible
until something forced a look at real timestamps.

**Nothing is being tuned on this.** Choosing an exit threshold because it would have improved these six trades is
fitting to the book's own history — the same error as tuning a model on its test set. The finding is recorded and
the threshold is untouched.

This supports the standing verdict rather than softening it: the entry rule selects tokens that collapse, and
faster exits are not the missing piece.

### 2026-09-20 (night) — correcting my own cadence claim, and a small real bias in the missing samples

The exit-latency note above ended with an incidental claim: median gap before those exits was 9.5 minutes
against a 5-minute cadence, so "the collector is sampling these tokens at about half its intended rate". That
claim was **wrong**, and it was wrong in the way this log keeps catching — generalising from six observations
that were not a random six.

Measured properly, over 618,828 inter-snapshot gaps across 9,967 tokens in the last 12 hours:

| bucket | p10 | p25 | median | p75 | p90 | target |
|---|---|---|---|---|---|---|
| young (≤72h old) | 5.0 | 5.0 | **5.0** | 5.0 | 10.0 | 5 min |
| old (>72h) | 60.0 | 60.0 | **60.0** | 60.0 | 60.0 | 60 min |

The collector hits its configured cadence exactly, at both tiers. The six exits I measured sat in the p90 tail,
and I read a tail as a central tendency. Nothing needed fixing, and had the "fix" been applied — shortening the
cadence config — it would have increased API load for no reason, chasing a problem that did not exist.

**There is a smaller real effect underneath it, though.** 13.5% of passes are missed (a gap over 6 minutes),
and those missed passes are not independent of what the price is doing:

| | share of intervals with a >20% price fall |
|---|---|
| after a normal gap (≤6 min) | 0.3% |
| after a missed pass (>6 min) | **0.6%** |

Twice the rate. Both numbers are small, so this is nowhere near large enough to explain the book's losses — the
collapses in the latency note were real, not artefacts of missing data. But the direction matters: samples go
missing slightly more often precisely when a token is falling, which is consistent with the feed dropping pairs
as they die. That is missing-not-at-random, the kind that biases labels toward survivors, and it is the same
family of problem as the liquidity-floor survivorship bug found this morning. Recorded for the record; too small
to act on, large enough to re-check as the dataset grows.

(One methodological note for anyone reading the raw script: mean returns are meaningless on this data. A token
priced in dust produces returns of 10^21 that swamp any average. Medians and threshold shares only.)

### 2026-09-20 (night) — an attempt to bound the remaining missing data, which did not work

The liquidity-floor fix restored collapses that were *recorded but filtered out*. It cannot restore collapses
that were never recorded, and the sampling-bias note above suggests some are not: a missed pass carries double
the chance of a large fall. `scripts/death_coverage.py` tried to bound that second hole by asking how much of a
dying token's final hour is present in `token_snapshots`.

| | snapshots in the final observed hour (12 = full) | share missing half the hour |
|---|---|---|
| dying tokens (no snapshot for >2h), n=250 | median **12**, mean 11.2 | 6% |
| living tokens (seen in last 15 min), n=250 | median **7**, mean 6.8 | 18% |

**This does not answer the question, for two reasons, and neither is fixable by tweaking the query.**

*The metric is blind by construction to the thing it was built to find.* It measures the final **observed** hour.
A token dies by ceasing to be returned by the feed, so its last snapshot is by definition the last moment the
feed was still answering — the failure is instantaneous at the end of the window, and whatever happens after it
is invisible to any query over the rows we hold. Full coverage up to `t_last` is therefore exactly what this
metric must report whether or not a collapse follows, so the median of 12 is not evidence of anything.

*The control is backwards and I cannot explain it.* Living tokens show worse coverage (7 of 12) than dying ones.
My first guess was that recently-discovered tokens cannot have a full prior hour, but adding a 90-minute minimum
span changed the sample not at all — twelve snapshots at five minutes already implies an hour. So the control's
shortfall has some other cause, and until that is understood it cannot serve as a baseline for anything.

Recorded as a failed measurement rather than quietly dropped, because the temptation was to report the "median 12
of 12, coverage is fine" line and move on — which would have been a reassuring number from an instrument that
cannot detect the problem it was pointed at. The question stands open: bounding the never-recorded collapses
needs an external reference (a second source's view of the same pairs), not a self-comparison within data that is
missing precisely where it matters.

Span at time of writing: 95h. The pre-registered 100h re-run of the walk-forward, calibration, horizon sweep and
ablation is still pending.

### 2026-09-20 (night) — the majors module has never taken a trade, and that is the system working

The memecoin side has absorbed this whole session. The majors module was left running and unexamined, which is
exactly how a quietly broken component survives. Checked now.

**It has taken zero trades.** 39 paper trades exist, all memecoin. Majors has produced 75 WATCH and 15 AVOID
signals and not one BUY-CANDIDATE, ever.

The reason is not a bug, a stalled feed or a crashed job — majors OHLCV is current, 32,502 bars per symbol
through 20 Sep, and the daily cycle is running. The reason is the gate:

| | |
|---|---|
| BUY-CANDIDATE threshold (`confidence_buy_min.majors`) | 0.58 |
| highest majors confidence ever produced | **0.382** |
| lowest | 0.359 |
| distinct confidence values across 90 signals | **7** |
| pooled base rate of the event being predicted | **0.3816** |

The model emits the base rate, for everything, to three decimal places. A 0.023 spread across ninety signals and
every symbol in the universe is not a model expressing weak views; it is a constant function with rounding. And
the walk-forward agrees: pooled AUC 0.480 for gradient boosting, 0.469 for the logistic model, 0.464 for the
rules baseline — all three below 0.500, all three worse than a coin flip.

So the module is doing the only correct thing available to it. It has no edge, it knows it has no edge, its
confidence sits at the base rate, and the threshold refuses to trade on that. **A dormant module here is the
safety property working, not a failure to investigate.** It would be trivial — and wrong — to "fix" this by
lowering `confidence_buy_min` until trades appeared; that would manufacture activity from a model that has
demonstrably nothing to say, and the paper book would then start losing money in a second module for the same
reason the first one does.

Recorded because the alternative was leaving "majors has never traded" as an unexplained silence on the
dashboard, which a reader would reasonably assume was a defect.

Not changed: the threshold, the features, or anything else about majors. The honest next step for that module is
better features, not a lower bar — and it is not this session's priority while the memecoin evaluation is still
being hardened.

### 2026-09-20 (night) — the number the whole project exists to produce

The spec's non-negotiable is a paper-trading dashboard comparing the system to a hold-BTC baseline. That
comparison had never been examined this session, so it was worth confirming it is real rather than a stub. It is,
and it is marked live: 141 equity marks per strategy, every 15 minutes, from 16 Sep 22:42 to now.

There are two baselines, not one — hold BTC, and an equal-weight basket of the top ten — each funded with the
same $10,000 as the system. After 98 hours:

| strategy | start | now | return |
|---|---|---|---|
| equal-weight top 10 | $10,000 | **$11,303** | **+13.0%** |
| hold BTC (the spec's baseline) | $10,000 | **$10,692** | **+6.9%** |
| memecoin rules (the system) | $10,000 | **$9,710** | **−2.9%** |
| majors (the system) | $10,000 | $10,000 | 0.0% — has never traded |

**The system lost money over a period when doing nothing made 6.9%.** Against the spec's own benchmark it is
behind by 9.8 percentage points in four days; against the equal-weight basket, by 15.9. The majors line is flat
because it has never opened a position, for the reasons established earlier tonight — that is the gate working,
but it also means half the system contributed nothing at all.

This is the number the project exists to produce, and it is the one that matters more than any AUC on this page.
A model that ranks unseen tokens at 0.75 and a paper book that trails a buy-and-hold by ten points are not in
tension: the ranking is real and the entry rule it is not yet wired to is what trades. But nobody should read the
model results as though the system were working. It is not working. It is losing, slowly, to a strategy that
requires no code at all.

Four days is a short window and a rising market flatters both baselines — BTC up 6.9% in four days is not
typical. That cuts both ways, though: the system is short-term by construction and had the same four days to work
with. No part of this is corrected for the market, because the comparison the spec asks for is exactly this one —
would you have been better off doing nothing.

Recorded as the headline. Nothing was changed.

### 2026-09-21 — the pre-registered 100-hour re-test

Four findings from the first 60–90 hours were recorded with a note that each would be re-measured past 100 hours
on data that had not informed it. This is that test. Everything ran off one frozen frame — 4,443,838 rows,
25,184 tokens, 99.7h — because a dataset growing mid-run is what manufactured a false result the first time.

**A limitation of my own design, first.** The new frame *contains* the old one: 99.7h against 88h, so roughly
88% of it is the same data. This is a weaker confirmation than "pre-registered re-test" implies, and calling it
out-of-sample would overstate it. Only about twelve hours are genuinely new. Where a result below is acted on,
the justification is effect size far above the measured noise floor, not independence.

#### 1. Horizon ordering — HELD, and the 12h case got worse

| horizon | AUC (88h) | AUC (99.7h) | decisions | prec@10% | ret@10% |
|---|---|---|---|---|---|
| **3h** | 0.734 | **0.740** | 2,176 | 71.6% | **+20.51%** |
| 6h | 0.704 | 0.702 | 1,644 | 59.7% | +10.59% |
| 12h | 0.681 | **0.635** | 1,009 | 42.6% | **−1.66%** |

Monotonic on both frames, and 12h degraded further — its top-decile return is now negative, meaning the longest
horizon's most confident picks lose money after costs.

**The default moves from 6h to 3h.** The pre-registered criterion was met, and the 3h-to-12h gap of 0.105 is five
times the ±0.02 noise floor measured for this pipeline — large enough to act on despite the frame overlap above.
Recorded here rather than presented as a tuning choice: this is a setting changed against a criterion written
before the data existed, which is the only circumstance in which this project changes one.

#### 2. Calibration — the useful half held, the tidy half did not

| | 88h | 99.7h |
|---|---|---|
| always predict base rate | 0.2256 | 0.2323 |
| **raw model** | **0.1904** | **0.2042** |
| isotonic | 0.2017 | 0.2135 |

The ordering reproduced exactly: raw beats isotonic, and both the "don't add a calibration layer" and "the raw
probabilities clear the minimum bar" conclusions stand.

**But one claim is retracted.** I wrote that the error "grows monotonically with confidence, so the model is most
wrong exactly where a position size would be read off it". It does not reproduce. The new reliability bins say
9.4→10.3 (+1.0), 32.1→26.7 (−5.4), 44.1→36.6 (−7.6), 51.9→50.5 (−1.5), 63.6→59.3 (−4.3). The model is
overconfident in the middle and mildly so at the top; the largest gap is now a middle band. General
overconfidence is real, monotonicity was pattern-matching on five noisy points. Added to the dashboard's
retractions list.

#### 3. Ablation — HOLDERS is definitively dead, and six features beat thirty-four

Two seeds, per the rule that deltas under ~0.03 are noise:

| group | delta (seed 0) | delta (seed 7) | alone (0) | alone (7) |
|---|---|---|---|---|
| PRICE | +0.017 | +0.012 | 0.618 | 0.618 |
| FLOW | −0.024 | −0.035 | 0.670 | 0.669 |
| **LIQUIDITY** | **−0.038** | **−0.038** | **0.712** | **0.715** |
| AGE | −0.004 | +0.006 | 0.617 | 0.626 |
| SAFETY | +0.009 | +0.009 | 0.604 | 0.602 |
| **HOLDERS** | −0.001 | +0.003 | **0.505** | **0.505** |

*HOLDERS is chance, for the fourth time* — 0.491, 0.494, 0.505, 0.505 across two frames and two seeds — and
removing it moves nothing. The pre-registration said prune if both runs agree. They agree. **Removed from
`FEATURES`.** The data is still collected and still built; it is simply not fed to the model, because ~85%
missing coverage is too thin to carry information. That is a statement about coverage, not about whether holder
concentration matters.

*LIQUIDITY alone scores 0.712 and 0.715 — higher than all 34 features together (0.702, 0.706).* Six features beat
thirty-four, on both seeds. Unlike the noisy deltas last time, this one is consistent and outside the noise
floor. It says the feature set is carrying dead weight beyond HOLDERS. Not acted on yet: a six-feature model is a
different model, and choosing it off this frame would be the selection error this log keeps catching. Pre-
registered for the next re-test.

**Verdict unchanged: still not shipping a signal.** The model ranks better than chance and the ranking survived
re-testing, but the system as it trades is still losing to doing nothing by 9.8 points.

### 2026-09-21 — verifying the changed defaults, and a third reading of the calibration curve

The horizon default moved to 3h and five features were pruned. Both were justified, but neither had been run
through the actual CLI path afterwards, and a sweep script agreeing with itself proves nothing. `predix
train-memecoin` and `predix calibrate-memecoin` at the new defaults:

| | sweep (99.7h frame) | CLI at new defaults (94.8h labelled) |
|---|---|---|
| decision-level AUC | 0.740 | **0.748** |
| precision @10% | 71.6% | 78.8% |
| return @10% | +20.51% | +24.33% |
| decisions | 2,176 | 2,404 |

The two agree within the ±0.02 noise floor on AUC. The span differs because `dataset()` drops rows whose labels
cannot be completed, so the labelled window ends a horizon before the last snapshot. **No discrepancy to chase**
— which was the thing worth checking, since two code paths computing the same quantity differently would have
invalidated everything above.

Calibration reproduced its main result a third time: raw 0.2067, isotonic 0.2198, always-base 0.2424. Raw wins,
isotonic hurts, the no-calibration-layer decision stands on three independent measurements.

**The retracted monotonicity claim now looks worse than merely unsupported.** Three readings of the top
reliability bin:

| frame | top bin says | happened | gap |
|---|---|---|---|
| 88h, 6h horizon | 67.3% | 58.3% | **−9.0%** |
| 99.7h, 6h horizon | 63.6% | 59.3% | −4.3% |
| 94.8h, 3h horizon | 64.8% | **72.6%** | **+7.7%** |

The sign flipped. The model was reported as reliably overconfident at the top; it is overconfident, then less so,
then *under*confident. Whatever these five-bin curves are measuring, it is not stable enough to support a
directional claim, and my original "most wrong exactly where a position size would be read off it" was reading a
pattern into noise twice over — once in the shape, once in the direction. The general finding survives: these
numbers rank better than they calibrate. Nothing finer than that is supportable.

Nothing changed as a result of this run. It was a verification, and it verified.

### 2026-10-22 — the first clean held-out test

The run was first started on 21 Sep and lost when the container was reset during a month-long gap; it died
before printing any held-out number, so the held-out window was still unseen and the protocol still valid. Re-run
on the identical data restored from the committed seed (`data/seed/`, 4,648,520 snapshots to 21 Sep 03:51).

Protocol (`scripts/holdout_selection.py`): candidate feature sets scored freely on everything before 20 Sep 09:39;
the final 12 hours held out and touched once, by the chosen set and the incumbent only. 3h horizon.

| feature set | selection window AUC | **held-out AUC** | held-out prec@10% | held-out ret@10% |
|---|---|---|---|---|
| incumbent (29 features) | 0.744 | **0.706** | 75.0% | +20.10% |
| FLOW+LIQ+AGE (15) — chosen | 0.760 | **0.745** | 79.3% | +23.95% |

Held-out: 824 decisions each. The other candidates (LIQUIDITY only 0.709, FLOW+LIQUIDITY 0.748, FLOW+LIQ+PRICE
0.742) were scored on the selection window only and are not evidence of anything.

**What it says.** The protocol did what it exists to do. The chosen set lost 0.015 between selection and held-out,
which is the expected winner's-curse shrinkage, and still beat the incumbent out of sample by 0.039 AUC, with
higher precision and return.

**Why the feature set is still not being changed.** The incumbent's own score moved from 0.744 to 0.706 between
the two windows — a 0.038 swing with nothing changed but the time period. That is the same size as the 0.039 gap
the test found. The ±0.02 noise floor measured earlier was between random seeds on the same data; between
windows the variation is evidently about twice that. So one 12-hour window of 824 decisions cannot tell a real
0.039 improvement from window-to-window drift. The result points the right way and is the strongest evidence yet
that the 29-feature model carries dead weight, but it is one draw.

**A finding that did not carry over.** This test exists because LIQUIDITY alone outscored all 34 features at the
6h horizon on both seeds. At the 3h default it was the *worst* candidate on the selection window (0.709). The
"six features beat thirty-four" result was specific to 6h and should not be repeated as a general claim.

**The held-out window is now spent.** The final 12 hours to 21 Sep 03:51 have been looked at once and can no
longer serve as held-out data for anything.

**What would settle it.** The cloud collector kept running unattended for the whole month — 226 scheduled runs by
22 Oct, all successful — so a month of data exists on the `data` branch that no analysis has touched. That is a
genuinely independent test set, with one caveat that has to be checked first: it was collected at the cloud's
sparse cadence, not the local 5-minute one, and features such as `r_5m` and `snapshots_seen` mean something
different on sparser sampling. If the cadence supports it, scoring both feature sets once on that month decides
this.

Verdict unchanged: still not shipping a signal.

### 2026-11-16 — two months in: the final verdict is no-go

The cloud collector ran unattended from 16 Sep to 16 Nov: 366 equity marks per strategy, 201 closed trades. The
cloud book is the book of record. Every strategy started with $10,000 of paper money.

| strategy | 21 Sep (98h) | 16 Nov (two months) | return |
|---|---|---|---|
| hold Bitcoin — the spec's benchmark | $10,692 | **$8,504** | **−15.0%** |
| equal-weight top 10 | $11,303 | $7,924 | −20.8% |
| memecoin rules — the system | $9,710 | **$7,169** | **−28.3%** |
| majors — the system | $10,000 | $10,000 | 0.0%, has still never traded |

**The system lost 28.3% while doing nothing lost 15.0%.** The market turned down hard after September, so both
baselines are now negative too, and the system is 13.3 points behind the benchmark. In September it trailed a
rising market by 9.8 points; over two months it trails a falling one by more. It lost to holding Bitcoin in both
directions, which is the answer the project was built to produce.

**The entry-rule verdict, restated on the larger sample as the standing rule requires.** The original table stays;
this sits beside it.

| | original (local book, to 20 Sep) | two months (cloud book, to 14 Nov) |
|---|---|---|
| exits after the LP-lock fix | 21 | **176** |
| win rate | 24% | 37% |
| average win / average loss | +$21 / −$44 | +$63.02 / −$62.13 |
| profit factor | 0.15 | 0.59 |
| expectancy per trade | −$28.39 | **−$15.91** |

Less bad than the first 21 exits suggested, and still negative on eight times the sample. The shape did not
change: 72 of the 176 exits were liquidity collapses, costing −$5,575, more than the whole net loss of −$2,800.
Every other exit type combined made money. The rule's problem is, as measured in September, that it buys tokens
whose pools then empty.

**The majors module stayed flat by never trading**, and over a period when Bitcoin fell 15% that made it the best
line on the chart. That is not skill. Its model emits the base rate for every coin and the gate correctly refuses
to act on it; a module that cannot lose because it cannot trade has not earned anything.

**The open feature-set question cannot be settled with this data.** The plan was to score the 15-feature and
29-feature memecoin models on the untouched month. The cloud samples each token a median of 4.6 hours apart
(10th–90th percentile 2.4–7.4 hours), against 5 minutes locally. A model whose default horizon is 3 hours and
whose features include 5-minute and 15-minute returns cannot be evaluated on samples further apart than its own
horizon, and holder snapshots are absent entirely (0 rows). Running it anyway would produce a number, and the
number would mean nothing. It stays open; closing it needs dense collection again, which needs either a public
repository (for long collection loops) or a machine that stays on.

**Final verdict: NO-GO.** The spec's bar was at least four weeks and thirty memecoin trades before a go/no-go
call; there are now eight weeks and 201. On that evidence:

- the rules-based entry is a consistent loser and should not be followed;
- the majors model has no edge and says so;
- the memecoin model ranks unseen tokens better than chance a few hours ahead (0.74 on dense data in September),
  which is real and is the one thing here worth continuing — but it has never been connected to a trade, its
  confidence is not calibrated well enough to size a position, and its best result has not been tested on data
  collected after it was found.

Nothing in this system should be used to decide a real trade.
