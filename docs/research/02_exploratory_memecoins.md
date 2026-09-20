# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 09:20 UTC from 17765 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 17322 | 0.0%            | 216283.7%     | 16.7%      | 10.6%                      | 6.0%                        | 15.8%                      | 82.9%  |
| 6h        | 17225 | 0.0%            | 36854702.9%   | 16.7%      | 11.5%                      | 6.7%                        | 18.0%                      | 84.4%  |
| 24h       | 15369 | 0.0%            | 6214279475.5% | 19.6%      | 14.0%                      | 9.1%                        | 20.4%                      | 85.1%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  2782 | 0.0%             | 26.6%        | 26.2%        | 39.9%  |
| ethereum |   487 | -0.7%            | 27.1%        | 37.6%        | 77.6%  |
| solana   | 12100 | 0.0%             | 10.6%        | 18.3%        | 95.8%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 9687 | 0.0%             | 8.3%                    | 18.5%                   | 95.0%         |             0 |
| PASS      | 2013 | 0.0%             | 13.4%                   | 21.1%                   | 92.4%         |             0 |
| WARN      | 3502 | 0.0%             | 30.3%                   | 25.4%                   | 53.0%         |             0 |
| unchecked |  167 | 0.0%             | 9.6%                    | 13.8%                   | 92.8%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 15243 | 0.0%             | 13.8%                   | 20.2%                   | 85.5%         |              0 |
| True     |   126 | -14.0%           | 42.9%                   | 35.7%                   | 32.5%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |     avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 3843 | 0.0%             | 8.4%                    | 13.9%                   | 98.0%         |  0           |
| Q2       | 3842 | 0.0%             | 6.5%                    | 14.1%                   | 99.3%         |  0           |
| Q3       | 3842 | 0.0%             | 7.1%                    | 15.1%                   | 94.7%         | 98.992       |
| Q4       | 3842 | 0.0%             | 34.0%                   | 38.4%                   | 48.3%         |  1.68101e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 3843 | 0.0%             | 3.7%                    | 10.1%                   | 91.2%         |           0.808 |
| Q2       | 3842 | -0.5%            | 11.7%                   | 27.2%                   | 89.2%         |           1.232 |
| Q3       | 3842 | 0.0%             | 14.9%                   | 11.4%                   | 81.1%         |           1.882 |
| Q4       | 3842 | -2.4%            | 25.7%                   | 32.8%                   | 78.9%         |           5.684 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 3818 | -0.4%            | 13.6%                   | 21.2%                   | 96.4%         |        0.005 |
| Q2       | 3818 | 0.0%             | 11.3%                   | 16.3%                   | 93.7%         |        0.035 |
| Q3       | 3817 | 0.0%             | 15.2%                   | 20.3%                   | 84.0%         |        0.062 |
| Q4       | 3818 | 0.0%             | 16.2%                   | 24.3%                   | 66.4%         |      627.594 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 3745 | 0.0%             | 5.7%                    | 14.8%                   | 98.0%         |            0     |
| Q2       | 3744 | 0.0%             | 6.0%                    | 14.5%                   | 99.3%         |            0     |
| Q3       | 3744 | 0.0%             | 7.5%                    | 14.7%                   | 91.3%         |            0.007 |
| Q4       | 3745 | 0.0%             | 34.0%                   | 39.5%                   | 50.4%         |          136.298 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
