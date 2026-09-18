# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 19:46 UTC from 9269 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 8918 | 0.0%            | 419345.0%      | 17.4%      | 11.8%                      | 6.6%                        | 17.4%                      | 79.7%  |
| 6h        | 7818 | 0.0%            | 80765567.1%    | 17.8%      | 13.4%                      | 7.6%                        | 20.2%                      | 82.0%  |
| 24h       | 4776 | 0.0%            | 11063154971.8% | 23.7%      | 18.5%                      | 12.4%                       | 23.1%                      | 81.8%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     | 1016 | 0.0%             | 33.5%        | 26.7%        | 39.3%  |
| ethereum |  175 | 0.0%             | 24.0%        | 36.6%        | 71.4%  |
| solana   | 3585 | 0.0%             | 14.0%        | 21.5%        | 94.4%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 3297 | 0.0%             | 9.9%                    | 20.3%                   | 93.8%         |             0 |
| PASS      |  140 | -1.4%            | 47.1%                   | 45.7%                   | 57.1%         |             0 |
| WARN      | 1334 | 0.0%             | 36.9%                   | 27.8%                   | 55.0%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 4714 | 0.0%             | 18.1%                   | 23.0%                   | 82.5%         |              0 |
| True     |   62 | -3.4%            | 51.6%                   | 33.9%                   | 27.4%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1194 | 0.0%             | 10.0%                   | 16.8%                   | 98.3%         |      0     |
| Q2       | 1194 | 0.0%             | 9.7%                    | 16.8%                   | 99.0%         |      0     |
| Q3       | 1194 | 0.0%             | 14.2%                   | 23.4%                   | 83.1%         |    775.584 |
| Q4       | 1194 | 0.0%             | 40.3%                   | 35.7%                   | 46.8%         | 256948     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1194 | 0.0%             | 4.3%                    | 11.4%                   | 87.2%         |           0.786 |
| Q2       | 1194 | -1.2%            | 14.3%                   | 30.6%                   | 86.5%         |           1.236 |
| Q3       | 1194 | 0.0%             | 23.5%                   | 15.2%                   | 79.2%         |           1.906 |
| Q4       | 1194 | -2.8%            | 32.1%                   | 35.4%                   | 74.3%         |           6.337 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1187 | -0.3%            | 14.2%                   | 22.0%                   | 96.0%         |        0.02  |
| Q2       | 1186 | 0.0%             | 17.6%                   | 18.3%                   | 90.1%         |        0.037 |
| Q3       | 1186 | 0.0%             | 23.4%                   | 27.2%                   | 76.8%         |        0.079 |
| Q4       | 1187 | 0.0%             | 19.2%                   | 25.6%                   | 65.1%         |      846.713 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1166 | 0.0%             | 6.4%                    | 18.0%                   | 98.3%         |            0     |
| Q2       | 1165 | 0.0%             | 8.7%                    | 16.6%                   | 99.0%         |            0     |
| Q3       | 1165 | 0.0%             | 18.4%                   | 18.6%                   | 74.8%         |            0.033 |
| Q4       | 1165 | -0.5%            | 36.6%                   | 41.6%                   | 53.5%         |          435.888 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
