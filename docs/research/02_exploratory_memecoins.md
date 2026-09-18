# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 12:26 UTC from 7598 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 7327 | 0.0%            | 47701.1%       | 17.5%      | 12.4%                      | 6.9%                        | 18.2%                      | 80.3%  |
| 6h        | 6491 | 0.0%            | 97270550.0%    | 18.0%      | 14.0%                      | 8.0%                        | 20.8%                      | 82.7%  |
| 24h       | 3326 | 0.0%            | 15111026319.4% | 23.9%      | 18.3%                      | 12.3%                       | 22.7%                      | 82.5%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  642 | 0.0%             | 36.4%        | 26.9%        | 37.5%  |
| ethereum |  120 | 0.0%             | 23.3%        | 38.3%        | 66.7%  |
| solana   | 2564 | 0.0%             | 13.5%        | 20.9%        | 94.5%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 2348 | 0.0%             | 9.6%                    | 21.0%                   | 94.3%         |             0 |
| PASS      |   75 | 1.2%             | 49.3%                   | 32.0%                   | 44.0%         |             0 |
| WARN      |  898 | 0.0%             | 38.4%                   | 26.4%                   | 55.5%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 3287 | 0.0%             | 17.9%                   | 22.5%                   | 83.3%         |              0 |
| True     |   39 | -2.2%            | 51.3%                   | 33.3%                   | 20.5%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 832 | 0.0%             | 9.4%                    | 17.8%                   | 99.0%         |      0     |
| Q2       | 831 | 0.0%             | 9.7%                    | 16.6%                   | 98.7%         |      0     |
| Q3       | 831 | 0.0%             | 13.7%                   | 22.5%                   | 86.0%         |    536.018 |
| Q4       | 832 | 0.0%             | 40.1%                   | 33.8%                   | 46.4%         | 344242     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 832 | 0.0%             | 4.7%                    | 11.7%                   | 87.1%         |           0.775 |
| Q2       | 831 | -1.3%            | 14.2%                   | 31.5%                   | 88.9%         |           1.201 |
| Q3       | 831 | 0.0%             | 22.3%                   | 14.6%                   | 81.2%         |           1.861 |
| Q4       | 832 | -1.2%            | 31.9%                   | 32.9%                   | 72.8%         |           5.782 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 826 | -0.1%            | 14.3%                   | 21.5%                   | 95.6%         |        0.019 |
| Q2       | 825 | 0.0%             | 19.2%                   | 18.7%                   | 88.0%         |        0.037 |
| Q3       | 825 | 0.0%             | 22.5%                   | 26.1%                   | 78.4%         |        0.076 |
| Q4       | 826 | 0.0%             | 17.4%                   | 25.1%                   | 69.2%         |      932.352 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 811 | 0.0%             | 6.5%                    | 18.7%                   | 99.0%         |            0     |
| Q2       | 811 | 0.0%             | 9.1%                    | 16.9%                   | 98.6%         |            0     |
| Q3       | 811 | 0.0%             | 17.5%                   | 15.4%                   | 76.1%         |            0.022 |
| Q4       | 811 | -2.0%            | 36.5%                   | 41.9%                   | 54.7%         |          625.637 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
