# Exploratory research: majors (7-day horizon)

_Generated 2026-09-16 21:57 UTC. Symbols: BTC. Daily bars 2023-01-01 to 2026-08-31, 1,339 symbol-days._

**Label**: from the next day's open, did price rise +8% before falling -5% within 7 days? Costs 0.1% per side are deducted. A 'hit rate' is the share of days where +8% came first; 'stop rate' where -5% came first; the rest expired flat.

## 1. Base rates (what happens if you buy on a random day)

| symbol   |    n | hit_rate   | stop_rate   | avg_7d_ret_after_cost   |
|:---------|-----:|:-----------|:------------|:------------------------|
| BTC      | 1332 | 20.12%     | 34.61%      | 0.15%                   |


**Hold-BTC baseline** over the same window: +373% total, max drawdown -53%, annualized vol 47%.

## 2. Momentum: trailing return buckets → next 7 days

Trailing 30-day return, quintiles (Q1 = worst past month, Q5 = best):

| r30   |   n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_r30 |
|:------|----:|:-------------------------|:------------|:------------------------|:----------------|----------:|
| Q1    | 261 | 18.77%                   | 45.21%      | -0.49%                  | -1.38%          |    -0.141 |
| Q2    | 260 | 18.85%                   | 35.0%       | 0.19%                   | -0.23%          |    -0.036 |
| Q3    | 260 | 20.0%                    | 28.46%      | 0.36%                   | -0.22%          |     0.019 |
| Q4    | 260 | 16.92%                   | 37.31%      | -0.45%                  | -1.45%          |     0.09  |
| Q5    | 261 | 22.61%                   | 30.65%      | 0.61%                   | -0.1%           |     0.256 |

Trailing 7-day return:

| r7   |   n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_r7 |
|:-----|----:|:-------------------------|:------------|:------------------------|:----------------|---------:|
| Q1   | 265 | 23.4%                    | 41.51%      | 0.07%                   | -0.75%          |   -0.073 |
| Q2   | 265 | 19.25%                   | 35.47%      | 0.06%                   | -0.57%          |   -0.021 |
| Q3   | 265 | 19.25%                   | 31.32%      | 0.2%                    | -0.46%          |    0.005 |
| Q4   | 265 | 17.74%                   | 33.21%      | -0.09%                  | -0.76%          |    0.033 |
| Q5   | 265 | 20.38%                   | 32.45%      | 0.37%                   | 0.14%           |    0.107 |

Distance from 90-day high (Q1 = furthest below the high):

| dist_90d_high   |   n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_dist_90d_high |
|:----------------|----:|:-------------------------|:------------|:------------------------|:----------------|--------------------:|
| Q1              | 249 | 16.87%                   | 31.73%      | 0.3%                    | 0.1%            |              -0.257 |
| Q2              | 248 | 25.4%                    | 35.89%      | 0.47%                   | -0.18%          |              -0.158 |
| Q3              | 249 | 14.86%                   | 35.74%      | -0.26%                  | -0.67%          |              -0.093 |
| Q4              | 248 | 15.73%                   | 37.9%       | -0.56%                  | -1.72%          |              -0.047 |
| Q5              | 249 | 23.29%                   | 31.73%      | 0.41%                   | -0.13%          |              -0.007 |

## 3. Funding rate: are crowded longs punished?

3-day average funding, annualized (Q5 = longs paying the most):

| funding_3d_ann   |   n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_funding_3d_ann |
|:-----------------|----:|:-------------------------|:------------|:------------------------|:----------------|---------------------:|
| Q1               | 266 | 21.05%                   | 29.7%       | 0.72%                   | 0.34%           |               -0.518 |
| Q2               | 266 | 16.54%                   | 36.09%      | -0.34%                  | -0.83%          |                3.722 |
| Q3               | 266 | 19.17%                   | 27.82%      | 0.51%                   | 0.11%           |                6.158 |
| Q4               | 385 | 19.22%                   | 38.96%      | -0.34%                  | -1.1%           |                9.867 |
| Q5               | 147 | 29.25%                   | 42.18%      | 0.6%                    | 0.02%           |               22.958 |

## 5. Fear & Greed (BTC only)

| fng   |   n | hit_rate(+8 before -5)   | stop_rate   | avg_7d_ret_after_cost   | median_7d_ret   |   avg_fng |
|:------|----:|:-------------------------|:------------|:------------------------|:----------------|----------:|
| Q1    |  99 | 22.22%                   | 39.39%      | 0.36%                   | -0.63%          |    11.667 |
| Q2    | 102 | 6.86%                    | 40.2%       | -0.96%                  | -1.03%          |    22.686 |
| Q3    |  82 | 13.41%                   | 28.05%      | -0.23%                  | -0.63%          |    29.683 |
| Q4    |  94 | 6.38%                    | 37.23%      | -1.11%                  | -1.36%          |    51.755 |

## 6. Simple rule baselines (walk-through, non-overlapping 7-day trades, after costs)

| rule                                        |   n |   hit |   avg_win |   avg_loss |   profit_factor | total_ret   |   max_dd |
|:--------------------------------------------|----:|------:|----------:|-----------:|----------------:|:------------|---------:|
| Random (all days)                           | 167 | 0.455 |     0.049 |     -0.037 |           1.103 | 16.09%      |   -0.49  |
| Momentum: r30 > 0                           | 111 | 0.495 |     0.048 |     -0.04  |           1.186 | 31.36%      |   -0.403 |
| Momentum: r30 > 0 and r7 > 0                |  92 | 0.489 |     0.047 |     -0.035 |           1.289 | 44.44%      |   -0.24  |
| Momentum + funding not extreme (< 30% ann.) | 108 | 0.528 |     0.048 |     -0.039 |           1.355 | 77.83%      |   -0.255 |
| Mean-reversion: r7 < -10%                   |  19 | 0.316 |     0.067 |     -0.046 |           0.675 | -20.12%     |   -0.341 |
| Contrarian funding: 3d funding negative     |  28 | 0.536 |     0.056 |     -0.035 |           1.816 | 40.05%      |   -0.101 |
| Fear: F&G < 30                              |  37 | 0.405 |     0.046 |     -0.039 |           0.801 | -19.05%     |   -0.358 |
| Greed: F&G > 70                             |   3 | 0     |     0     |     -0.037 |           0     | -10.87%     |   -0.06  |

Per-year hit rate for the momentum rule (stability check):

|   ts |   n | hit_rate   | avg_7d_ret_after_cost   |
|-----:|----:|:-----------|:------------------------|
| 2023 | 220 | 24.09%     | 0.79%                   |
| 2024 | 234 | 27.35%     | 0.15%                   |
| 2025 | 167 | 14.97%     | 0.09%                   |
| 2026 | 122 | 7.38%      | -0.43%                  |

## 7. Plain-language reading

_(filled in by hand after reviewing the tables; see the summary in the session notes.)_
