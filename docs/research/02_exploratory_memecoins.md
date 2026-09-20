# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 16:57 UTC from 21189 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 20737 | 0.0%            | 203807.0%     | 17.0%      | 10.5%                      | 6.0%                        | 15.5%                      | 83.7%  |
| 6h        | 18496 | 0.0%            | 34322677.1%   | 16.7%      | 11.4%                      | 6.7%                        | 17.8%                      | 84.4%  |
| 24h       | 17081 | 0.0%            | 5869625041.4% | 19.4%      | 14.2%                      | 9.4%                        | 20.5%                      | 85.2%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  3154 | 0.0%             | 26.0%        | 25.6%        | 41.3%  |
| ethereum |   525 | -0.7%            | 27.2%        | 36.6%        | 77.7%  |
| solana   | 13402 | 0.0%             | 10.9%        | 18.7%        | 95.8%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|------:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 11112 | 0.0%             | 8.2%                    | 18.7%                   | 95.2%         |             0 |
| PASS      |  2056 | 0.0%             | 13.9%                   | 21.4%                   | 91.9%         |             0 |
| WARN      |  3908 | 0.0%             | 31.5%                   | 25.3%                   | 53.2%         |             0 |
| unchecked |     5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 16944 | 0.0%             | 14.0%                   | 20.4%                   | 85.6%         |              0 |
| True     |   137 | -13.3%           | 40.1%                   | 34.3%                   | 31.4%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |     avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4271 | 0.0%             | 8.8%                    | 14.2%                   | 98.2%         |  0           |
| Q2       | 4270 | 0.0%             | 6.7%                    | 14.6%                   | 99.3%         |  0           |
| Q3       | 4270 | 0.0%             | 7.2%                    | 15.6%                   | 95.3%         | 86.678       |
| Q4       | 4270 | 0.0%             | 34.1%                   | 37.6%                   | 48.0%         |  1.94496e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 4271 | 0.0%             | 3.6%                    | 11.2%                   | 91.7%         |           0.812 |
| Q2       | 4270 | -0.7%            | 11.3%                   | 27.1%                   | 89.4%         |           1.246 |
| Q3       | 4270 | 0.0%             | 16.3%                   | 11.2%                   | 81.1%         |           1.899 |
| Q4       | 4270 | -2.3%            | 25.6%                   | 32.6%                   | 78.6%         |           5.619 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4245 | -0.4%            | 13.7%                   | 21.3%                   | 96.6%         |        0.006 |
| Q2       | 4245 | 0.0%             | 11.9%                   | 17.1%                   | 93.8%         |        0.034 |
| Q3       | 4245 | 0.0%             | 15.1%                   | 19.6%                   | 84.4%         |        0.059 |
| Q4       | 4245 | 0.0%             | 16.4%                   | 24.5%                   | 66.3%         |      643.49  |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 4169 | 0.0%             | 6.1%                    | 15.1%                   | 98.1%         |            0     |
| Q2       | 4168 | 0.0%             | 6.1%                    | 15.0%                   | 99.3%         |            0     |
| Q3       | 4168 | 0.0%             | 7.7%                    | 15.1%                   | 92.0%         |            0.006 |
| Q4       | 4169 | 0.0%             | 34.1%                   | 38.8%                   | 50.0%         |          122.542 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
