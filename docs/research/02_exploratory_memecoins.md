# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 08:16 UTC from 3359 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 3338 | 0.0%            | 4.0%          | 18.4%      | 7.5%                       | 4.2%                        | 11.0%                      | 62.0%  |
| 6h        | 3313 | 0.0%            | 4962.8%       | 19.8%      | 11.3%                      | 6.5%                        | 21.9%                      | 68.5%  |
| 24h       | 3001 | 0.0%            | 54748665.7%   | 22.5%      | 15.2%                      | 9.9%                        | 25.1%                      | 71.8%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  656 | 0.0%             | 27.3%        | 22.7%        | 39.0%  |
| ethereum |  275 | 0.0%             | 8.4%         | 23.3%        | 73.8%  |
| solana   | 2070 | -0.5%            | 12.3%        | 26.1%        | 81.9%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 1567 | 0.0%             | 8.2%                    | 21.1%                   | 80.5%         |             0 |
| PASS      |  189 | -10.9%           | 24.9%                   | 44.4%                   | 62.4%         |             0 |
| WARN      |  666 | 0.0%             | 30.0%                   | 28.5%                   | 53.6%         |             0 |
| unchecked |  579 | -0.1%            | 14.0%                   | 25.9%                   | 72.4%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 2830 | 0.0%             | 14.7%                   | 24.4%                   | 73.8%         |              0 |
| True     |  171 | -16.6%           | 24.0%                   | 37.4%                   | 39.2%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |      avg liq0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| Q1       | 751 | 0.0%             | 10.8%                   | 13.6%                   | 97.6%         |    0          |
| Q2       | 750 | 0.0%             | 6.4%                    | 16.0%                   | 97.5%         |    0          |
| Q3       | 750 | -1.8%            | 19.9%                   | 35.1%                   | 50.7%         | 4650.1        |
| Q4       | 750 | 0.0%             | 23.7%                   | 35.9%                   | 41.5%         |    2.9963e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 751 | 0.0%             | 4.9%                    | 9.5%                    | 73.2%         |           0.806 |
| Q2       | 750 | -10.2%           | 16.7%                   | 36.5%                   | 73.7%         |           1.193 |
| Q3       | 750 | 0.0%             | 14.4%                   | 18.8%                   | 69.2%         |           1.803 |
| Q4       | 750 | 0.0%             | 24.8%                   | 35.7%                   | 71.1%         |           6.245 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 746 | 0.0%             | 17.3%                   | 19.3%                   | 88.2%         |        0.028 |
| Q2       | 746 | 0.0%             | 15.0%                   | 25.7%                   | 81.4%         |        0.082 |
| Q3       | 745 | 0.0%             | 13.6%                   | 31.7%                   | 64.8%         |        0.276 |
| Q4       | 746 | -0.3%            | 15.3%                   | 24.4%                   | 54.2%         |     1591.43  |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 712 | 0.0%             | 5.2%                    | 15.4%                   | 96.9%         |            0     |
| Q2       | 711 | 0.0%             | 6.5%                    | 17.0%                   | 97.7%         |            0     |
| Q3       | 711 | -0.6%            | 22.2%                   | 38.4%                   | 43.0%         |            0.204 |
| Q4       | 712 | -1.5%            | 23.2%                   | 35.1%                   | 43.5%         |          712.599 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
