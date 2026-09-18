# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 09:15 UTC from 6868 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 6574 | 0.0%            | 53164.7%       | 17.9%      | 12.7%                      | 7.1%                        | 18.3%                      | 80.7%  |
| 6h        | 6413 | 0.0%            | 98453631.7%    | 17.9%      | 14.1%                      | 8.1%                        | 20.8%                      | 82.6%  |
| 24h       | 2465 | 0.0%            | 20021436676.6% | 25.4%      | 19.2%                      | 13.3%                       | 23.1%                      | 81.6%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  472 | 0.0%             | 37.7%        | 27.3%        | 37.7%  |
| ethereum |  102 | 0.0%             | 21.6%        | 34.3%        | 62.7%  |
| solana   | 1891 | 0.0%             | 14.4%        | 21.4%        | 93.5%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 1715 | -0.0%            | 10.2%                   | 21.5%                   | 93.3%         |             0 |
| PASS      |   65 | 3.4%             | 50.8%                   | 27.7%                   | 38.5%         |             0 |
| WARN      |  680 | 0.0%             | 39.0%                   | 26.9%                   | 56.8%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 2430 | 0.0%             | 18.8%                   | 22.9%                   | 82.4%         |              0 |
| True     |   35 | -8.0%            | 45.7%                   | 34.3%                   | 22.9%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 617 | 0.0%             | 9.9%                    | 17.3%                   | 99.0%         |      0     |
| Q2       | 616 | 0.0%             | 10.2%                   | 15.6%                   | 98.5%         |      0     |
| Q3       | 616 | 0.0%             | 16.2%                   | 26.8%                   | 82.6%         |    905.815 |
| Q4       | 616 | 0.0%             | 40.4%                   | 32.6%                   | 46.1%         | 452784     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 617 | 0.0%             | 5.0%                    | 12.0%                   | 84.8%         |           0.772 |
| Q2       | 616 | -2.0%            | 15.4%                   | 31.3%                   | 87.7%         |           1.194 |
| Q3       | 616 | 0.0%             | 23.2%                   | 14.9%                   | 81.7%         |           1.847 |
| Q4       | 616 | -0.5%            | 33.1%                   | 34.1%                   | 72.2%         |           5.91  |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 613 | 0.0%             | 16.2%                   | 20.9%                   | 91.8%         |        0.022 |
| Q2       | 613 | 0.0%             | 21.4%                   | 20.2%                   | 87.8%         |        0.041 |
| Q3       | 612 | 0.0%             | 22.1%                   | 28.8%                   | 80.2%         |        0.09  |
| Q4       | 613 | 0.0%             | 17.5%                   | 23.0%                   | 68.0%         |     1185.08  |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 600 | 0.0%             | 6.5%                    | 18.5%                   | 99.0%         |            0     |
| Q2       | 599 | 0.0%             | 9.0%                    | 15.5%                   | 98.5%         |            0     |
| Q3       | 599 | 0.0%             | 19.4%                   | 18.7%                   | 71.0%         |            0.034 |
| Q4       | 600 | -2.0%            | 38.3%                   | 42.2%                   | 56.0%         |          845.294 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
