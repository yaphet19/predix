# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 10:21 UTC from 7127 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 6904 | 0.0%            | 50623.4%       | 17.8%      | 12.6%                      | 7.0%                        | 18.3%                      | 80.6%  |
| 6h        | 6491 | 0.0%            | 97270550.0%    | 18.0%      | 14.0%                      | 8.0%                        | 20.8%                      | 82.7%  |
| 24h       | 2851 | 0.0%            | 17435947379.1% | 24.5%      | 18.6%                      | 12.8%                       | 22.3%                      | 82.0%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  550 | 0.0%             | 36.5%        | 26.5%        | 36.9%  |
| ethereum |  107 | 0.0%             | 23.4%        | 36.4%        | 64.5%  |
| solana   | 2194 | 0.0%             | 13.8%        | 20.5%        | 94.2%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 1998 | 0.0%             | 9.9%                    | 20.7%                   | 93.9%         |             0 |
| PASS      |   66 | 3.2%             | 50.0%                   | 27.3%                   | 39.4%         |             0 |
| WARN      |  782 | 0.0%             | 38.1%                   | 26.0%                   | 55.8%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 2815 | 0.0%             | 18.2%                   | 22.1%                   | 82.8%         |              0 |
| True     |   36 | -6.2%            | 47.2%                   | 33.3%                   | 22.2%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 713 | 0.0%             | 10.0%                   | 16.7%                   | 99.2%         |      0     |
| Q2       | 713 | 0.0%             | 9.8%                    | 16.3%                   | 98.6%         |      0     |
| Q3       | 712 | 0.0%             | 13.2%                   | 22.8%                   | 83.6%         |    678.415 |
| Q4       | 713 | 0.0%             | 41.2%                   | 33.4%                   | 46.8%         | 394546     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 713 | 0.0%             | 4.6%                    | 11.1%                   | 86.4%         |           0.78  |
| Q2       | 713 | -1.9%            | 14.9%                   | 31.7%                   | 88.1%         |           1.202 |
| Q3       | 712 | 0.0%             | 23.0%                   | 14.0%                   | 81.6%         |           1.863 |
| Q4       | 713 | -0.5%            | 31.7%                   | 32.3%                   | 72.1%         |           5.835 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 708 | 0.0%             | 15.3%                   | 20.1%                   | 94.2%         |        0.021 |
| Q2       | 708 | 0.0%             | 20.1%                   | 18.1%                   | 87.3%         |        0.039 |
| Q3       | 708 | 0.0%             | 21.8%                   | 27.8%                   | 79.7%         |        0.082 |
| Q4       | 708 | 0.0%             | 17.5%                   | 23.7%                   | 68.4%         |     1026.53  |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 695 | 0.0%             | 6.6%                    | 17.8%                   | 99.1%         |            0     |
| Q2       | 694 | 0.0%             | 8.8%                    | 16.1%                   | 98.6%         |            0     |
| Q3       | 694 | 0.0%             | 18.2%                   | 15.7%                   | 73.2%         |            0.026 |
| Q4       | 695 | -2.0%            | 37.1%                   | 41.7%                   | 55.5%         |          729.885 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
