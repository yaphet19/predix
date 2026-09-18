# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 13:29 UTC from 7738 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 7618 | 0.0%            | 45881.1%       | 17.4%      | 12.3%                      | 6.9%                        | 18.0%                      | 80.5%  |
| 6h        | 6491 | 0.0%            | 97270550.0%    | 18.0%      | 14.0%                      | 8.0%                        | 20.8%                      | 82.7%  |
| 24h       | 3693 | 0.0%            | 14236736558.5% | 23.9%      | 18.2%                      | 12.3%                       | 22.6%                      | 82.6%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  713 | 0.0%             | 36.3%        | 27.1%        | 37.3%  |
| ethereum |  134 | 0.0%             | 23.9%        | 38.1%        | 67.2%  |
| solana   | 2846 | 0.0%             | 13.4%        | 20.8%        | 94.7%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 2610 | 0.0%             | 9.5%                    | 20.6%                   | 94.3%         |             0 |
| PASS      |   84 | 0.0%             | 47.6%                   | 38.1%                   | 48.8%         |             0 |
| WARN      |  994 | 0.0%             | 38.6%                   | 26.7%                   | 55.2%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 3650 | 0.0%             | 17.9%                   | 22.5%                   | 83.3%         |              0 |
| True     |   43 | -2.2%            | 46.5%                   | 32.6%                   | 25.6%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 924 | 0.0%             | 9.2%                    | 17.5%                   | 98.6%         |      0     |
| Q2       | 923 | 0.0%             | 9.8%                    | 16.4%                   | 98.8%         |      0     |
| Q3       | 923 | 0.0%             | 13.2%                   | 22.3%                   | 86.7%         |    499.944 |
| Q4       | 923 | 0.0%             | 40.7%                   | 34.2%                   | 46.5%         | 316010     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 924 | 0.0%             | 4.2%                    | 11.6%                   | 87.7%         |           0.769 |
| Q2       | 923 | -1.2%            | 14.6%                   | 30.8%                   | 87.4%         |           1.209 |
| Q3       | 923 | 0.0%             | 22.1%                   | 14.6%                   | 82.1%         |           1.873 |
| Q4       | 923 | -1.8%            | 32.0%                   | 33.5%                   | 73.3%         |           5.907 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 917 | -0.2%            | 14.6%                   | 22.2%                   | 95.7%         |        0.019 |
| Q2       | 917 | 0.0%             | 18.2%                   | 17.8%                   | 89.6%         |        0.036 |
| Q3       | 917 | 0.0%             | 23.2%                   | 26.7%                   | 77.4%         |        0.074 |
| Q4       | 917 | 0.0%             | 17.2%                   | 24.3%                   | 68.8%         |      930.885 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 902 | 0.0%             | 6.5%                    | 18.2%                   | 98.6%         |            0     |
| Q2       | 902 | 0.0%             | 9.0%                    | 16.7%                   | 98.8%         |            0     |
| Q3       | 902 | 0.0%             | 16.6%                   | 16.0%                   | 77.7%         |            0.021 |
| Q4       | 902 | -1.1%            | 37.5%                   | 41.7%                   | 54.0%         |          562.62  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
