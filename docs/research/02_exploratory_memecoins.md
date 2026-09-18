# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 17:40 UTC from 8640 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 8313 | 0.0%            | 42045.4%       | 17.5%      | 12.1%                      | 6.8%                        | 17.7%                      | 80.0%  |
| 6h        | 7432 | 0.0%            | 84960334.6%    | 17.7%      | 13.5%                      | 7.7%                        | 20.4%                      | 82.0%  |
| 24h       | 4418 | 0.0%            | 11948412156.1% | 23.6%      | 18.5%                      | 12.2%                       | 23.0%                      | 81.7%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  933 | 0.0%             | 34.0%        | 26.6%        | 38.2%  |
| ethereum |  157 | 0.0%             | 22.9%        | 35.7%        | 68.8%  |
| solana   | 3328 | 0.0%             | 13.9%        | 21.4%        | 94.6%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 3058 | 0.0%             | 9.7%                    | 20.3%                   | 93.9%         |             0 |
| PASS      |  115 | -1.4%            | 47.8%                   | 46.1%                   | 53.9%         |             0 |
| WARN      | 1240 | 0.0%             | 37.4%                   | 27.6%                   | 54.8%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 4363 | 0.0%             | 18.1%                   | 22.8%                   | 82.4%         |              0 |
| True     |   55 | -2.2%            | 50.9%                   | 34.5%                   | 29.1%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1105 | 0.0%             | 9.1%                    | 16.7%                   | 98.5%         |      0     |
| Q2       | 1104 | 0.0%             | 9.9%                    | 17.4%                   | 98.9%         |      0     |
| Q3       | 1104 | 0.0%             | 13.9%                   | 22.6%                   | 83.1%         |    710.406 |
| Q4       | 1105 | 0.0%             | 41.0%                   | 35.1%                   | 46.5%         | 273673     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1105 | 0.0%             | 4.3%                    | 11.4%                   | 87.0%         |           0.777 |
| Q2       | 1104 | -1.2%            | 14.4%                   | 31.2%                   | 86.7%         |           1.228 |
| Q3       | 1104 | 0.0%             | 23.1%                   | 14.6%                   | 79.8%         |           1.894 |
| Q4       | 1105 | -2.6%            | 32.0%                   | 34.8%                   | 73.5%         |           6.274 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1098 | -0.3%            | 14.5%                   | 22.0%                   | 95.8%         |        0.02  |
| Q2       | 1097 | 0.0%             | 17.9%                   | 18.0%                   | 90.2%         |        0.037 |
| Q3       | 1097 | 0.0%             | 24.2%                   | 27.9%                   | 76.0%         |        0.078 |
| Q4       | 1097 | 0.0%             | 17.8%                   | 24.5%                   | 65.8%         |      904.17  |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1080 | 0.0%             | 6.3%                    | 17.8%                   | 98.4%         |            0     |
| Q2       | 1080 | 0.0%             | 8.7%                    | 17.4%                   | 98.9%         |            0     |
| Q3       | 1079 | 0.0%             | 17.9%                   | 17.5%                   | 74.8%         |            0.03  |
| Q4       | 1080 | -0.5%            | 37.3%                   | 41.3%                   | 53.2%         |          470.102 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
