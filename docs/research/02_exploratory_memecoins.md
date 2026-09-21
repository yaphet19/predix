# Exploratory research: newly discovered memecoins

_Generated 2026-09-21 03:53 UTC from 25879 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return         | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 25501 | 0.0%            | 4047968774203536.0% | 16.9%      | 10.2%                      | 5.8%                        | 15.4%                      | 84.0%  |
| 6h        | 23395 | 0.0%            | 4412363853027631.0% | 16.7%      | 11.1%                      | 6.6%                        | 17.5%                      | 85.2%  |
| 24h       | 17225 | 0.0%            | 5820555410.5%       | 19.4%      | 14.2%                      | 9.4%                        | 20.7%                      | 84.9%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  3174 | 0.0%             | 25.9%        | 25.5%        | 41.2%  |
| ethereum |   534 | -0.5%            | 27.2%        | 36.5%        | 77.7%  |
| solana   | 13517 | 0.0%             | 10.9%        | 19.0%        | 95.5%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|------:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 11214 | 0.0%             | 8.2%                    | 18.9%                   | 94.9%         |             0 |
| PASS      |  2065 | 0.0%             | 13.8%                   | 21.6%                   | 91.9%         |             0 |
| WARN      |  3941 | 0.0%             | 31.5%                   | 25.6%                   | 53.0%         |             0 |
| unchecked |     5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 17063 | 0.0%             | 14.0%                   | 20.6%                   | 85.4%         |              0 |
| True     |   162 | -14.6%           | 35.2%                   | 37.0%                   | 33.3%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |      avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| Q1       | 4307 | 0.0%             | 8.8%                    | 14.3%                   | 98.1%         |   0           |
| Q2       | 4306 | 0.0%             | 6.7%                    | 14.7%                   | 99.3%         |   0           |
| Q3       | 4306 | 0.0%             | 7.2%                    | 15.5%                   | 94.1%         | 114.903       |
| Q4       | 4306 | 0.0%             | 34.0%                   | 38.3%                   | 48.2%         |   1.92938e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 4307 | 0.0%             | 3.7%                    | 11.3%                   | 91.4%         |           0.812 |
| Q2       | 4306 | -0.8%            | 11.4%                   | 27.7%                   | 88.9%         |           1.245 |
| Q3       | 4306 | 0.0%             | 16.1%                   | 11.2%                   | 80.8%         |           1.896 |
| Q4       | 4306 | -2.3%            | 25.7%                   | 32.6%                   | 78.5%         |           5.604 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4281 | -0.4%            | 13.8%                   | 21.3%                   | 96.6%         |        0.006 |
| Q2       | 4281 | 0.0%             | 11.8%                   | 17.1%                   | 93.7%         |        0.034 |
| Q3       | 4281 | 0.0%             | 15.3%                   | 20.2%                   | 84.2%         |        0.06  |
| Q4       | 4281 | 0.0%             | 16.3%                   | 24.7%                   | 65.4%         |      658.202 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 4203 | 0.0%             | 6.1%                    | 15.2%                   | 98.0%         |            0     |
| Q2       | 4203 | 0.0%             | 6.1%                    | 15.0%                   | 99.3%         |            0     |
| Q3       | 4203 | 0.0%             | 8.0%                    | 15.5%                   | 91.0%         |            0.007 |
| Q4       | 4203 | 0.0%             | 33.7%                   | 39.2%                   | 49.9%         |          121.561 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
