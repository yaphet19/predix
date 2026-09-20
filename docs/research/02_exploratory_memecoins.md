# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 22:23 UTC from 23601 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return         | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 23253 | 0.0%            | 4439308979958041.5% | 16.9%      | 10.4%                      | 6.0%                        | 15.5%                      | 83.9%  |
| 6h        | 20877 | 0.0%            | 30408761.6%         | 16.8%      | 11.2%                      | 6.6%                        | 17.5%                      | 85.0%  |
| 24h       | 17129 | 0.0%            | 5853176795.5%       | 19.4%      | 14.2%                      | 9.4%                        | 20.6%                      | 85.1%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  3155 | 0.0%             | 26.0%        | 25.5%        | 41.3%  |
| ethereum |   526 | -0.8%            | 27.2%        | 36.5%        | 77.6%  |
| solana   | 13448 | 0.0%             | 10.9%        | 18.8%        | 95.6%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|------:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 11143 | 0.0%             | 8.2%                    | 18.7%                   | 95.1%         |             0 |
| PASS      |  2060 | 0.0%             | 13.8%                   | 21.6%                   | 91.9%         |             0 |
| WARN      |  3921 | 0.0%             | 31.5%                   | 25.5%                   | 53.1%         |             0 |
| unchecked |     5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 16979 | 0.0%             | 14.0%                   | 20.5%                   | 85.5%         |              0 |
| True     |   150 | -13.6%           | 38.0%                   | 34.7%                   | 32.0%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |     avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4283 | 0.0%             | 8.8%                    | 14.3%                   | 98.1%         |  0           |
| Q2       | 4282 | 0.0%             | 6.7%                    | 14.6%                   | 99.3%         |  0           |
| Q3       | 4282 | 0.0%             | 7.2%                    | 15.7%                   | 94.8%         | 98.043       |
| Q4       | 4282 | 0.0%             | 34.1%                   | 37.9%                   | 48.0%         |  1.93995e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 4283 | 0.0%             | 3.6%                    | 11.3%                   | 91.5%         |           0.812 |
| Q2       | 4282 | -0.7%            | 11.3%                   | 27.4%                   | 89.1%         |           1.245 |
| Q3       | 4282 | 0.0%             | 16.2%                   | 11.2%                   | 81.1%         |           1.898 |
| Q4       | 4282 | -2.3%            | 25.7%                   | 32.6%                   | 78.5%         |           5.61  |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4257 | -0.4%            | 13.8%                   | 21.3%                   | 96.6%         |        0.006 |
| Q2       | 4257 | 0.0%             | 11.9%                   | 17.1%                   | 93.7%         |        0.034 |
| Q3       | 4257 | 0.0%             | 15.2%                   | 19.9%                   | 84.4%         |        0.06  |
| Q4       | 4257 | 0.0%             | 16.3%                   | 24.6%                   | 65.8%         |      650.905 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 4181 | 0.0%             | 6.1%                    | 15.1%                   | 98.1%         |            0     |
| Q2       | 4180 | 0.0%             | 6.1%                    | 15.0%                   | 99.3%         |            0     |
| Q3       | 4180 | 0.0%             | 7.7%                    | 15.4%                   | 91.6%         |            0.007 |
| Q4       | 4181 | 0.0%             | 34.1%                   | 39.0%                   | 49.9%         |          122.194 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
