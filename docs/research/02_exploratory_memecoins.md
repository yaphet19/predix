# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 11:24 UTC from 7327 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 7127 | 0.0%            | 49039.7%       | 17.7%      | 12.5%                      | 7.0%                        | 18.1%                      | 80.5%  |
| 6h        | 6491 | 0.0%            | 97270550.0%    | 18.0%      | 14.0%                      | 8.0%                        | 20.8%                      | 82.7%  |
| 24h       | 3199 | 0.0%            | 15552078731.2% | 24.1%      | 18.2%                      | 12.4%                       | 22.2%                      | 82.6%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  609 | 0.0%             | 37.1%        | 26.8%        | 36.9%  |
| ethereum |  110 | 0.0%             | 24.5%        | 38.2%        | 65.5%  |
| solana   | 2480 | 0.0%             | 13.3%        | 20.3%        | 94.6%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 2272 | 0.0%             | 9.6%                    | 20.6%                   | 94.3%         |             0 |
| PASS      |   69 | 3.0%             | 49.3%                   | 29.0%                   | 42.0%         |             0 |
| WARN      |  853 | 0.0%             | 38.7%                   | 26.0%                   | 55.3%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 3161 | 0.0%             | 17.8%                   | 22.0%                   | 83.4%         |              0 |
| True     |   38 | -3.3%            | 50.0%                   | 31.6%                   | 21.1%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 800 | 0.0%             | 9.4%                    | 17.4%                   | 99.0%         |       0    |
| Q2       | 800 | 0.0%             | 9.6%                    | 16.1%                   | 98.6%         |       0    |
| Q3       | 799 | 0.0%             | 13.4%                   | 21.9%                   | 86.7%         |     502.64 |
| Q4       | 800 | 0.0%             | 40.5%                   | 33.2%                   | 46.1%         |  354590    |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 800 | 0.0%             | 4.8%                    | 11.2%                   | 86.8%         |           0.772 |
| Q2       | 800 | -1.2%            | 13.5%                   | 30.4%                   | 89.1%         |           1.194 |
| Q3       | 799 | 0.0%             | 22.3%                   | 14.9%                   | 81.9%         |           1.854 |
| Q4       | 800 | -0.7%            | 32.4%                   | 32.1%                   | 72.8%         |           5.719 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 794 | -0.1%            | 14.2%                   | 21.5%                   | 95.5%         |        0.019 |
| Q2       | 794 | 0.0%             | 19.3%                   | 18.1%                   | 87.8%         |        0.037 |
| Q3       | 793 | 0.0%             | 22.1%                   | 25.2%                   | 79.2%         |        0.076 |
| Q4       | 794 | 0.0%             | 17.8%                   | 24.4%                   | 69.3%         |      916.769 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 780 | 0.0%             | 6.4%                    | 18.3%                   | 99.0%         |            0     |
| Q2       | 780 | 0.0%             | 9.0%                    | 16.4%                   | 98.6%         |            0     |
| Q3       | 780 | 0.0%             | 16.7%                   | 15.0%                   | 77.2%         |            0.021 |
| Q4       | 780 | -0.6%            | 37.4%                   | 41.2%                   | 54.1%         |          650.451 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
