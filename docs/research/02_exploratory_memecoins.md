# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 11:35 UTC from 18681 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 18337 | 0.0%            | 204815.7%     | 16.7%      | 10.6%                      | 6.1%                        | 15.7%                      | 83.0%  |
| 6h        | 17225 | 0.0%            | 36854702.9%   | 16.7%      | 11.5%                      | 6.7%                        | 18.0%                      | 84.4%  |
| 24h       | 16292 | 0.0%            | 6082227841.0% | 19.6%      | 14.2%                      | 9.3%                        | 20.6%                      | 85.1%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  2948 | 0.0%             | 26.7%        | 26.2%        | 39.5%  |
| ethereum |   499 | -0.9%            | 27.7%        | 37.7%        | 78.0%  |
| solana   | 12845 | 0.0%             | 10.8%        | 18.6%        | 95.8%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|------:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 10500 | 0.0%             | 8.3%                    | 18.8%                   | 95.2%         |             0 |
| PASS      |  2043 | 0.0%             | 13.6%                   | 21.1%                   | 92.1%         |             0 |
| WARN      |  3744 | 0.0%             | 31.0%                   | 25.3%                   | 52.9%         |             0 |
| unchecked |     5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 16164 | 0.0%             | 14.0%                   | 20.5%                   | 85.5%         |              0 |
| True     |   128 | -14.0%           | 43.0%                   | 35.2%                   | 32.0%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |     avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4073 | 0.0%             | 8.7%                    | 14.3%                   | 98.1%         |  0           |
| Q2       | 4073 | 0.0%             | 6.5%                    | 14.4%                   | 99.3%         |  0           |
| Q3       | 4073 | 0.0%             | 7.3%                    | 15.8%                   | 94.7%         | 98.92        |
| Q4       | 4073 | 0.0%             | 34.2%                   | 37.9%                   | 48.2%         |  1.60702e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 4073 | 0.0%             | 3.7%                    | 10.9%                   | 91.6%         |           0.81  |
| Q2       | 4073 | -0.6%            | 11.3%                   | 27.2%                   | 89.4%         |           1.238 |
| Q3       | 4073 | 0.0%             | 16.1%                   | 11.5%                   | 80.7%         |           1.892 |
| Q4       | 4073 | -2.3%            | 25.7%                   | 32.7%                   | 78.7%         |           5.679 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4049 | -0.4%            | 13.7%                   | 21.4%                   | 96.4%         |        0.006 |
| Q2       | 4048 | 0.0%             | 11.6%                   | 17.0%                   | 93.8%         |        0.034 |
| Q3       | 4048 | 0.0%             | 15.3%                   | 20.2%                   | 84.3%         |        0.06  |
| Q4       | 4048 | 0.0%             | 16.4%                   | 24.3%                   | 66.1%         |      617.813 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 3974 | 0.0%             | 6.0%                    | 15.1%                   | 98.0%         |            0     |
| Q2       | 3973 | 0.0%             | 5.9%                    | 14.9%                   | 99.3%         |            0     |
| Q3       | 3973 | 0.0%             | 7.8%                    | 15.3%                   | 91.4%         |            0.007 |
| Q4       | 3973 | 0.0%             | 34.2%                   | 39.1%                   | 50.2%         |          128.541 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
