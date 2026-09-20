# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 12:37 UTC from 19143 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 18700 | 0.0%            | 200839.9%     | 16.8%      | 10.5%                      | 6.0%                        | 15.7%                      | 83.2%  |
| 6h        | 17248 | 0.0%            | 36805557.6%   | 16.7%      | 11.5%                      | 6.7%                        | 18.0%                      | 84.3%  |
| 24h       | 16729 | 0.0%            | 5993052402.2% | 19.5%      | 14.3%                      | 9.4%                        | 20.6%                      | 85.1%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  3020 | 0.0%             | 26.8%        | 26.3%        | 39.4%  |
| ethereum |   508 | -0.9%            | 27.8%        | 37.6%        | 78.0%  |
| solana   | 13201 | 0.0%             | 10.9%        | 18.7%        | 95.9%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|------:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 10815 | 0.0%             | 8.2%                    | 18.8%                   | 95.3%         |             0 |
| PASS      |  2051 | 0.0%             | 13.7%                   | 21.5%                   | 92.1%         |             0 |
| WARN      |  3858 | 0.0%             | 31.4%                   | 25.3%                   | 53.2%         |             0 |
| unchecked |     5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 16598 | 0.0%             | 14.0%                   | 20.5%                   | 85.6%         |              0 |
| True     |   131 | -13.9%           | 42.0%                   | 34.4%                   | 31.3%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |     avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4183 | 0.0%             | 8.7%                    | 14.3%                   | 98.1%         |  0           |
| Q2       | 4182 | 0.0%             | 6.6%                    | 14.4%                   | 99.4%         |  0           |
| Q3       | 4182 | 0.0%             | 7.4%                    | 16.0%                   | 94.8%         | 96.683       |
| Q4       | 4182 | 0.0%             | 34.3%                   | 37.9%                   | 48.3%         |  1.98069e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 4183 | 0.0%             | 3.7%                    | 11.2%                   | 91.8%         |           0.81  |
| Q2       | 4182 | -0.6%            | 11.2%                   | 27.1%                   | 89.5%         |           1.241 |
| Q3       | 4182 | 0.0%             | 16.4%                   | 11.5%                   | 80.8%         |           1.895 |
| Q4       | 4182 | -2.4%            | 25.7%                   | 32.6%                   | 78.6%         |           5.66  |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4157 | -0.4%            | 13.8%                   | 21.6%                   | 96.5%         |        0.006 |
| Q2       | 4157 | 0.0%             | 11.9%                   | 17.0%                   | 93.6%         |        0.034 |
| Q3       | 4156 | 0.0%             | 15.4%                   | 20.1%                   | 84.3%         |        0.06  |
| Q4       | 4157 | 0.0%             | 16.3%                   | 24.2%                   | 66.3%         |      645.198 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 4081 | 0.0%             | 6.1%                    | 15.1%                   | 98.0%         |            0     |
| Q2       | 4081 | 0.0%             | 6.0%                    | 14.9%                   | 99.3%         |            0     |
| Q3       | 4081 | 0.0%             | 7.8%                    | 15.5%                   | 91.6%         |            0.007 |
| Q4       | 4081 | 0.0%             | 34.3%                   | 39.0%                   | 50.3%         |          125.168 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
