# Exploratory research: newly discovered memecoins

_Generated 2026-09-19 01:36 UTC from 11794 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 11440 | 0.0%            | 326898.9%     | 16.8%      | 11.0%                      | 6.2%                        | 16.8%                      | 81.3%  |
| 6h        |  9213 | 0.0%            | 68904308.0%   | 18.0%      | 12.7%                      | 7.3%                        | 19.4%                      | 81.4%  |
| 24h       |  6094 | 0.0%            | 8790982284.0% | 23.4%      | 18.2%                      | 12.2%                       | 23.7%                      | 83.1%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     | 1282 | 0.0%             | 33.2%        | 28.1%        | 44.0%  |
| ethereum |  255 | -0.0%            | 24.3%        | 36.5%        | 76.1%  |
| solana   | 4557 | 0.0%             | 13.7%        | 21.7%        | 94.4%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 4222 | 0.0%             | 9.7%                    | 20.6%                   | 94.1%         |             0 |
| PASS      |  179 | -3.0%            | 47.5%                   | 46.4%                   | 63.1%         |             0 |
| WARN      | 1688 | 0.0%             | 36.4%                   | 29.1%                   | 57.8%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 6016 | 0.0%             | 17.8%                   | 23.5%                   | 83.7%         |              0 |
| True     |   78 | -17.6%           | 50.0%                   | 38.5%                   | 30.8%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1524 | 0.0%             | 11.1%                   | 15.7%                   | 98.1%         |      0     |
| Q2       | 1523 | 0.0%             | 9.3%                    | 16.3%                   | 99.1%         |      0     |
| Q3       | 1523 | 0.0%             | 13.1%                   | 23.6%                   | 86.5%         |    622.015 |
| Q4       | 1524 | 0.0%             | 39.4%                   | 39.2%                   | 48.6%         | 234991     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1524 | 0.0%             | 4.6%                    | 11.7%                   | 87.1%         |           0.787 |
| Q2       | 1523 | -0.9%            | 13.7%                   | 31.0%                   | 86.8%         |           1.225 |
| Q3       | 1523 | 0.0%             | 22.7%                   | 15.0%                   | 80.9%         |           1.891 |
| Q4       | 1524 | -3.8%            | 32.0%                   | 36.9%                   | 77.4%         |           6.354 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1515 | -0.1%            | 14.4%                   | 21.3%                   | 95.8%         |        0.021 |
| Q2       | 1515 | 0.0%             | 16.3%                   | 18.6%                   | 91.4%         |        0.038 |
| Q3       | 1515 | 0.0%             | 22.1%                   | 27.2%                   | 79.1%         |        0.078 |
| Q4       | 1515 | 0.0%             | 20.5%                   | 28.1%                   | 66.5%         |      734.594 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1477 | 0.0%             | 6.8%                    | 17.3%                   | 98.0%         |            0     |
| Q2       | 1476 | 0.0%             | 8.5%                    | 16.7%                   | 99.1%         |            0     |
| Q3       | 1476 | 0.0%             | 16.6%                   | 18.5%                   | 77.4%         |            0.028 |
| Q4       | 1477 | -9.7%            | 36.3%                   | 45.3%                   | 55.6%         |          344.035 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
