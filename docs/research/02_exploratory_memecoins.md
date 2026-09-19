# Exploratory research: newly discovered memecoins

_Generated 2026-09-19 03:42 UTC from 12619 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 12139 | 0.0%            | 308077.4%     | 16.7%      | 11.0%                      | 6.2%                        | 16.8%                      | 81.8%  |
| 6h        | 10050 | 0.0%            | 63165710.6%   | 17.5%      | 12.4%                      | 7.2%                        | 19.1%                      | 81.8%  |
| 24h       |  6491 | 0.0%            | 8693813212.9% | 23.6%      | 18.0%                      | 12.1%                       | 23.7%                      | 83.2%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     | 1361 | 0.0%             | 32.6%        | 28.2%        | 44.5%  |
| ethereum |  273 | -0.4%            | 24.2%        | 36.3%        | 75.8%  |
| solana   | 4857 | 0.0%             | 13.5%        | 21.8%        | 94.5%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 4502 | 0.0%             | 9.6%                    | 20.6%                   | 94.2%         |             0 |
| PASS      |  194 | -7.8%            | 45.4%                   | 47.9%                   | 63.4%         |             0 |
| WARN      | 1790 | 0.0%             | 36.1%                   | 29.0%                   | 58.0%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 6411 | 0.0%             | 17.6%                   | 23.5%                   | 83.9%         |              0 |
| True     |   80 | -20.8%           | 48.8%                   | 40.0%                   | 31.2%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1623 | 0.0%             | 11.7%                   | 15.7%                   | 97.8%         |      0     |
| Q2       | 1623 | 0.0%             | 9.2%                    | 16.5%                   | 99.2%         |      0     |
| Q3       | 1622 | 0.0%             | 12.6%                   | 23.7%                   | 87.4%         |    581.204 |
| Q4       | 1623 | 0.0%             | 38.4%                   | 39.1%                   | 48.6%         | 222836     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1623 | 0.0%             | 4.6%                    | 11.6%                   | 87.6%         |           0.787 |
| Q2       | 1623 | -1.0%            | 13.4%                   | 31.5%                   | 86.6%         |           1.226 |
| Q3       | 1622 | 0.0%             | 22.4%                   | 14.9%                   | 80.6%         |           1.895 |
| Q4       | 1623 | -3.9%            | 31.5%                   | 36.9%                   | 78.3%         |           6.344 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1614 | -0.1%            | 14.4%                   | 21.4%                   | 95.7%         |        0.021 |
| Q2       | 1613 | 0.0%             | 15.8%                   | 18.7%                   | 91.9%         |        0.038 |
| Q3       | 1613 | 0.0%             | 21.5%                   | 27.3%                   | 79.6%         |        0.077 |
| Q4       | 1614 | 0.0%             | 20.6%                   | 28.0%                   | 66.4%         |      762.992 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1571 | 0.0%             | 6.7%                    | 17.3%                   | 97.7%         |            0     |
| Q2       | 1570 | 0.0%             | 8.4%                    | 16.8%                   | 99.2%         |            0     |
| Q3       | 1570 | 0.0%             | 15.6%                   | 18.5%                   | 77.6%         |            0.026 |
| Q4       | 1571 | -10.7%           | 35.8%                   | 45.6%                   | 56.3%         |          323.515 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
