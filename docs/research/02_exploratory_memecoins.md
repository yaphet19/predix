# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 10:28 UTC from 18258 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 17827 | 0.0%            | 210675.0%     | 16.8%      | 10.6%                      | 6.0%                        | 15.9%                      | 82.9%  |
| 6h        | 17225 | 0.0%            | 36854702.9%   | 16.7%      | 11.5%                      | 6.7%                        | 18.0%                      | 84.4%  |
| 24h       | 15878 | 0.0%            | 6018354136.9% | 19.5%      | 14.1%                      | 9.2%                        | 20.5%                      | 85.1%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  2860 | 0.0%             | 26.8%        | 26.2%        | 39.7%  |
| ethereum |   495 | -0.7%            | 27.5%        | 37.6%        | 77.8%  |
| solana   | 12523 | 0.0%             | 10.6%        | 18.5%        | 95.8%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|------:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 10138 | 0.0%             | 8.3%                    | 18.7%                   | 95.1%         |             0 |
| PASS      |  2037 | 0.0%             | 13.5%                   | 21.0%                   | 92.2%         |             0 |
| WARN      |  3617 | 0.0%             | 30.8%                   | 25.4%                   | 53.0%         |             0 |
| unchecked |    86 | 0.0%             | 8.1%                    | 14.0%                   | 93.0%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 15751 | 0.0%             | 13.9%                   | 20.4%                   | 85.6%         |              0 |
| True     |   127 | -14.1%           | 42.5%                   | 35.4%                   | 32.3%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |     avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 3970 | 0.0%             | 8.4%                    | 14.2%                   | 98.1%         |  0           |
| Q2       | 3969 | 0.0%             | 6.5%                    | 14.3%                   | 99.3%         |  0           |
| Q3       | 3969 | 0.0%             | 7.3%                    | 15.5%                   | 94.9%         | 94.905       |
| Q4       | 3970 | 0.0%             | 34.2%                   | 38.1%                   | 48.3%         |  1.64765e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 3970 | 0.0%             | 3.7%                    | 10.6%                   | 91.4%         |           0.808 |
| Q2       | 3969 | -0.5%            | 11.5%                   | 27.3%                   | 89.3%         |           1.232 |
| Q3       | 3969 | 0.0%             | 15.4%                   | 11.5%                   | 81.1%         |           1.884 |
| Q4       | 3970 | -2.4%            | 25.7%                   | 32.7%                   | 78.7%         |           5.68  |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 3945 | -0.4%            | 13.6%                   | 21.5%                   | 96.6%         |        0.005 |
| Q2       | 3945 | 0.0%             | 11.5%                   | 16.7%                   | 93.9%         |        0.034 |
| Q3       | 3944 | 0.0%             | 15.3%                   | 20.4%                   | 84.0%         |        0.061 |
| Q4       | 3945 | 0.0%             | 16.3%                   | 24.0%                   | 66.3%         |      625.625 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 3872 | 0.0%             | 5.8%                    | 15.0%                   | 98.0%         |            0     |
| Q2       | 3871 | 0.0%             | 6.0%                    | 14.8%                   | 99.3%         |            0     |
| Q3       | 3871 | 0.0%             | 7.6%                    | 15.1%                   | 91.5%         |            0.007 |
| Q4       | 3872 | 0.0%             | 34.2%                   | 39.3%                   | 50.4%         |          131.862 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
