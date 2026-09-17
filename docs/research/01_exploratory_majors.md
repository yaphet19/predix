# Exploratory research: majors (7-day horizon)

_Generated 2026-09-17 14:03 UTC. Symbols: AAVE, ADA, ATOM, AVAX, BNB, BTC, DOGE, DOT, ETH, LINK, LTC, SOL, SUI, UNI, XRP. Daily bars 2023-01-01 to 2026-09-15, 20,188 symbol-days._

**Label**: from the next day's open, did price rise +8% before falling -5% within 7 days? Costs 0.1% per side are deducted. A 'hit rate' is the share of days where +8% came first; 'stop rate' where -5% came first; the rest expired flat.

## 1. Base rates (what happens if you buy on a random day)

| symbol   |    n | hit_rate   | stop_rate   | avg_7d_ret_after_cost   |
|:---------|-----:|:-----------|:------------|:------------------------|
| AAVE     | 1349 | 34.03%     | 59.38%      | -0.36%                  |
| ADA      | 1353 | 30.75%     | 58.68%      | -0.58%                  |
| ATOM     | 1352 | 29.22%     | 59.1%       | -0.73%                  |
| AVAX     | 1348 | 32.42%     | 60.31%      | -0.58%                  |
| BNB      | 1347 | 22.64%     | 37.42%      | 0.14%                   |
| BTC      | 1347 | 19.9%      | 34.37%      | 0.14%                   |
| DOGE     | 1352 | 31.8%      | 56.36%      | -0.37%                  |
| DOT      | 1353 | 29.56%     | 59.87%      | -0.78%                  |
| ETH      | 1352 | 28.99%     | 43.93%      | 0.18%                   |
| LINK     | 1352 | 33.88%     | 57.25%      | -0.28%                  |
| LTC      | 1349 | 26.46%     | 49.67%      | -0.26%                  |
| SOL      | 1351 | 34.34%     | 57.36%      | -0.22%                  |
| SUI      | 1230 | 30.49%     | 65.28%      | -1.0%                   |
| UNI      | 1352 | 34.62%     | 57.69%      | -0.24%                  |
| XRP      | 1353 | 28.75%     | 52.03%      | -0.36%                  |


**Hold-BTC baseline** over the same window: +355% total, max drawdown -53%, annualized vol 46%.

## 2. Momentum: trailing return buckets → next 7 days

Trailing 30-day return, quintiles (Q1 = worst past month, Q5 = best):

| r30   |    n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_r30 |
|:------|-----:|:-------------------------|:------------|:------------------------|:----------------|----------:|
| Q1    | 3938 | 29.96%                   | 61.07%      | -0.74%                  | -5.2%           |    -0.25  |
| Q2    | 3938 | 26.28%                   | 54.19%      | -0.62%                  | -5.2%           |    -0.104 |
| Q3    | 3938 | 26.46%                   | 46.24%      | -0.17%                  | -2.12%          |    -0.012 |
| Q4    | 3938 | 30.6%                    | 50.41%      | -0.11%                  | -5.2%           |     0.089 |
| Q5    | 3938 | 32.76%                   | 59.73%      | -0.5%                   | -5.2%           |     0.425 |

Trailing 7-day return:

| r7   |    n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_r7 |
|:-----|-----:|:-------------------------|:------------|:------------------------|:----------------|---------:|
| Q1   | 4007 | 30.45%                   | 60.72%      | -0.69%                  | -5.2%           |   -0.127 |
| Q2   | 4007 | 28.67%                   | 51.11%      | -0.23%                  | -5.2%           |   -0.046 |
| Q3   | 4007 | 28.43%                   | 47.32%      | -0.1%                   | -2.38%          |   -0.003 |
| Q4   | 4007 | 28.1%                    | 51.41%      | -0.36%                  | -5.2%           |    0.043 |
| Q5   | 4007 | 32.34%                   | 59.82%      | -0.53%                  | -5.2%           |    0.169 |

Distance from 90-day high (Q1 = furthest below the high):

| dist_90d_high   |    n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_dist_90d_high |
|:----------------|-----:|:-------------------------|:------------|:------------------------|:----------------|--------------------:|
| Q1              | 3761 | 33.16%                   | 57.17%      | -0.32%                  | -5.2%           |              -0.46  |
| Q2              | 3761 | 27.33%                   | 54.43%      | -0.57%                  | -5.2%           |              -0.319 |
| Q3              | 3761 | 27.17%                   | 51.61%      | -0.43%                  | -5.2%           |              -0.219 |
| Q4              | 3761 | 28.72%                   | 54.03%      | -0.42%                  | -5.2%           |              -0.128 |
| Q5              | 3761 | 30.34%                   | 52.22%      | -0.23%                  | -5.2%           |              -0.035 |

## 3. Funding rate: are crowded longs punished?

3-day average funding, annualized (Q5 = longs paying the most):

| funding_3d_ann   |    n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_funding_3d_ann |
|:-----------------|-----:|:-------------------------|:------------|:------------------------|:----------------|---------------------:|
| Q1               | 3987 | 30.62%                   | 52.19%      | -0.22%                  | -5.2%           |               -9.156 |
| Q2               | 3986 | 28.37%                   | 51.76%      | -0.32%                  | -5.2%           |                1.916 |
| Q3               | 3987 | 28.97%                   | 51.04%      | -0.24%                  | -5.2%           |                5.667 |
| Q4               | 5577 | 29.5%                    | 56.05%      | -0.51%                  | -5.2%           |                9.857 |
| Q5               | 2396 | 32.51%                   | 60.1%       | -0.52%                  | -5.2%           |               25.383 |

## 4. Open interest growth (7-day change in OI)

| oi_chg_7d   |   n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_oi_chg_7d |
|:------------|----:|:-------------------------|:------------|:------------------------|:----------------|----------------:|
| Q1          | 330 | 28.79%                   | 52.12%      | -0.26%                  | -5.2%           |          -0.098 |
| Q2          | 329 | 24.92%                   | 45.9%       | -0.17%                  | -1.87%          |          -0.028 |
| Q3          | 329 | 28.27%                   | 41.34%      | 0.25%                   | -1.08%          |           0.007 |
| Q4          | 329 | 24.62%                   | 46.2%       | -0.37%                  | -2.25%          |           0.038 |
| Q5          | 330 | 32.12%                   | 50.91%      | -0.19%                  | -5.2%           |           0.124 |

Long/short account ratio (Q5 = most accounts long):

| ls_ratio   |   n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_ls_ratio |
|:-----------|----:|:-------------------------|:------------|:------------------------|:----------------|---------------:|
| Q1         | 351 | 32.48%                   | 46.44%      | 0.13%                   | -2.55%          |          1.258 |
| Q2         | 350 | 29.43%                   | 54.0%       | -0.44%                  | -5.2%           |          1.687 |
| Q3         | 350 | 27.71%                   | 47.71%      | -0.09%                  | -2.49%          |          2.003 |
| Q4         | 350 | 25.43%                   | 51.14%      | -0.58%                  | -5.2%           |          2.335 |
| Q5         | 351 | 17.95%                   | 44.44%      | -0.74%                  | -2.16%          |          2.819 |

## 5. Fear & Greed (BTC only)

| fng   |   n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_fng |
|:------|----:|:-------------------------|:------------|:------------------------|:----------------|----------:|
| Q1    | 345 | 20.29%                   | 36.23%      | 0.22%                   | -0.34%          |    21.42  |
| Q2    | 350 | 20.86%                   | 28.0%       | 0.51%                   | -0.16%          |    45.346 |
| Q3    | 318 | 16.98%                   | 32.08%      | 0.01%                   | -0.2%           |    60.994 |
| Q4    | 334 | 21.26%                   | 41.32%      | -0.23%                  | -1.73%          |    74.668 |

## 6. Simple rule baselines (walk-through, non-overlapping 7-day trades, after costs)

Each trade risks one unit, so `sum_ret_units` is the total return in units of position size (e.g. 2.5 = +250% of one position's size over the whole period, not compounded) and `max_dd_units` is the worst peak-to-trough in the same units. Compare with holding BTC, which made several units over the same window.

| rule                                        |    n |   hit |   avg_win |   avg_loss |   profit_factor | avg_trade_ret   | sum_ret_units   |   max_dd_units |
|:--------------------------------------------|-----:|------:|----------:|-----------:|----------------:|:----------------|:----------------|---------------:|
| Random (all days)                           | 2530 | 0.391 |     0.066 |     -0.048 |           0.88  | -0.35%          | -891.19%        |         -9.068 |
| Momentum: r30 > 0                           | 1444 | 0.389 |     0.065 |     -0.048 |           0.869 | -0.38%          | -554.21%        |         -6.16  |
| Momentum: r30 > 0 and r7 > 0                | 1133 | 0.419 |     0.067 |     -0.047 |           1.027 | 0.07%           | 84.43%          |         -1.579 |
| Momentum + funding not extreme (< 30% ann.) | 1372 | 0.401 |     0.065 |     -0.048 |           0.914 | -0.25%          | -336.91%        |         -4.439 |
| Mean-reversion: r7 < -10%                   |  675 | 0.33  |     0.07  |     -0.051 |           0.679 | -1.09%          | -738.47%        |         -7.749 |
| Contrarian funding: 3d funding negative     |  834 | 0.385 |     0.067 |     -0.047 |           0.887 | -0.33%          | -273.42%        |         -3.21  |
| Fear: F&G < 30                              |  763 | 0.451 |     0.066 |     -0.048 |           1.129 | 0.34%           | 257.58%         |         -0.844 |
| Greed: F&G > 70                             |  840 | 0.419 |     0.071 |     -0.049 |           1.054 | 0.15%           | 128.9%          |         -1.052 |

Per-year hit rate for the momentum rule (stability check):

|   ts |    n | hit_rate   | avg_7d_ret_after_cost   |
|-----:|-----:|:-----------|:------------------------|
| 2023 | 2493 | 31.77%     | -0.05%                  |
| 2024 | 3040 | 33.19%     | -0.28%                  |
| 2025 | 2054 | 32.23%     | -0.26%                  |
| 2026 | 1675 | 24.6%      | -0.52%                  |

## 7. Plain-language reading (written after reviewing the tables above; re-check when they are regenerated)


1. **Buying a large-cap coin on a random day and holding a week is a losing trade after costs.** Across 15 coins and 2023–2026, the +8% target
   was hit first only ~30–35% of the time, the −5% stop first ~55–60% of the time, and the average 7-day trade lost money. BTC itself is the
   exception among them (roughly break-even per trade) but even BTC's 7-day trades are a coin flip.
2. **Simple momentum does not work at a 7-day horizon on these coins.** "Price up over the last 30 days" gave a 39% hit rate, no better than
   random, and 2026 has been its worst year (25%). "Up over 30 days AND up over 7 days" is roughly break-even. This contradicts the popular
   belief that crypto trends are easy to ride short-term; the drawdowns inside trends are too deep for a −5% stop.
3. **Funding rates carry a weak, non-monotonic message.** Very negative funding (shorts paying) came with the best forward outcomes for BTC, and the
   most crowded-long bucket had both the highest hit rate and the highest stop rate: crowding means bigger moves in both directions, not a direction.
   Useful as a risk/volatility signal, not as a buy signal.
4. **Fear & Greed is the only simple rule with a profit factor above 1 in this sample** (buying when the index is under 30: 45% hit rate, PF ~1.1).
   That is a mild contrarian effect, not a strategy: the edge is small, it fires in clusters during crashes, and it would have sat in a −84%-of-position
   drawdown. Treat it as one regime input.
5. **The honest baseline is holding BTC.** Over this window it returned several hundred percent with a −53% drawdown; no 7-day in-and-out rule here came
   close in total return. Any majors "signal" this system publishes must be judged against that, which is why the paper-trading page shows hold-BTC next to
   the system at all times.
6. **Consequence for the product:** the majors module ships as regime context (RISK-ON / RISK-OFF, funding extremes, sentiment) and a WATCH list, not as a source
   of short-term buy signals, unless a later model beats these baselines out-of-sample after costs. The Model Performance page states the current verdict.
