# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 15:36 UTC from 8132 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 7973 | 0.0%            | 43837.9%       | 17.3%      | 12.1%                      | 6.7%                        | 17.9%                      | 80.4%  |
| 6h        | 7005 | 0.0%            | 90139213.7%    | 18.0%      | 13.8%                      | 8.0%                        | 20.6%                      | 82.3%  |
| 24h       | 4117 | 0.0%            | 12814581513.1% | 23.9%      | 18.3%                      | 12.2%                       | 22.8%                      | 82.3%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  831 | 0.0%             | 34.9%        | 26.7%        | 37.4%  |
| ethereum |  145 | 0.0%             | 23.4%        | 37.2%        | 68.3%  |
| solana   | 3141 | 0.0%             | 13.7%        | 21.1%        | 94.8%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 2880 | 0.0%             | 9.6%                    | 20.5%                   | 94.3%         |             0 |
| PASS      |   98 | -0.0%            | 45.9%                   | 43.9%                   | 54.1%         |             0 |
| WARN      | 1134 | 0.0%             | 38.2%                   | 27.0%                   | 54.6%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 4069 | 0.0%             | 18.0%                   | 22.7%                   | 82.9%         |              0 |
| True     |   48 | -3.3%            | 45.8%                   | 35.4%                   | 27.1%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1030 | 0.0%             | 9.2%                    | 17.2%                   | 98.5%         |      0     |
| Q2       | 1029 | 0.0%             | 10.1%                   | 17.3%                   | 98.8%         |      0     |
| Q3       | 1029 | 0.0%             | 13.0%                   | 21.7%                   | 84.4%         |    596.594 |
| Q4       | 1029 | 0.0%             | 41.0%                   | 35.1%                   | 47.3%         | 289055     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1030 | 0.0%             | 4.1%                    | 11.7%                   | 87.9%         |           0.774 |
| Q2       | 1029 | -1.2%            | 14.4%                   | 30.8%                   | 87.0%         |           1.221 |
| Q3       | 1029 | 0.0%             | 23.1%                   | 14.8%                   | 80.6%         |           1.886 |
| Q4       | 1029 | -2.3%            | 31.8%                   | 34.0%                   | 73.7%         |           6.23  |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1023 | -0.2%            | 14.6%                   | 22.1%                   | 96.0%         |        0.02  |
| Q2       | 1022 | 0.0%             | 18.1%                   | 18.2%                   | 90.2%         |        0.036 |
| Q3       | 1022 | 0.0%             | 23.7%                   | 26.6%                   | 75.8%         |        0.076 |
| Q4       | 1023 | 0.0%             | 17.4%                   | 24.9%                   | 68.0%         |      873.944 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1006 | 0.0%             | 6.3%                    | 18.2%                   | 98.5%         |            0     |
| Q2       | 1006 | 0.0%             | 9.0%                    | 17.2%                   | 98.8%         |            0     |
| Q3       | 1006 | 0.0%             | 16.9%                   | 16.1%                   | 75.7%         |            0.025 |
| Q4       | 1006 | -0.6%            | 37.6%                   | 41.8%                   | 54.5%         |          504.592 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
