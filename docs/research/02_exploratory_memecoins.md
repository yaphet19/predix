# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 20:12 UTC from 22673 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return         | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 22231 | 0.0%            | 4643345442978272.0% | 17.0%      | 10.4%                      | 6.0%                        | 15.5%                      | 83.8%  |
| 6h        | 19877 | 0.0%            | 31938603.7%         | 16.8%      | 11.3%                      | 6.7%                        | 17.7%                      | 84.8%  |
| 24h       | 17107 | 0.0%            | 5860704117.1%       | 19.4%      | 14.2%                      | 9.4%                        | 20.6%                      | 85.1%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  3154 | 0.0%             | 26.0%        | 25.6%        | 41.3%  |
| ethereum |   526 | -0.8%            | 27.2%        | 36.5%        | 77.6%  |
| solana   | 13427 | 0.0%             | 10.9%        | 18.8%        | 95.7%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|------:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 11129 | 0.0%             | 8.2%                    | 18.7%                   | 95.2%         |             0 |
| PASS      |  2058 | 0.0%             | 13.8%                   | 21.5%                   | 91.9%         |             0 |
| WARN      |  3915 | 0.0%             | 31.5%                   | 25.4%                   | 53.2%         |             0 |
| unchecked |     5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 16961 | 0.0%             | 14.0%                   | 20.5%                   | 85.6%         |              0 |
| True     |   146 | -13.6%           | 38.4%                   | 34.9%                   | 32.9%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |     avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4277 | 0.0%             | 8.8%                    | 14.2%                   | 98.1%         |  0           |
| Q2       | 4277 | 0.0%             | 6.7%                    | 14.6%                   | 99.3%         |  0           |
| Q3       | 4276 | 0.0%             | 7.2%                    | 15.6%                   | 95.0%         | 93.139       |
| Q4       | 4277 | 0.0%             | 34.1%                   | 37.8%                   | 48.1%         |  1.94206e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 4277 | 0.0%             | 3.6%                    | 11.2%                   | 91.6%         |           0.812 |
| Q2       | 4277 | -0.7%            | 11.3%                   | 27.3%                   | 89.3%         |           1.245 |
| Q3       | 4276 | 0.0%             | 16.2%                   | 11.2%                   | 81.1%         |           1.898 |
| Q4       | 4277 | -2.3%            | 25.7%                   | 32.5%                   | 78.5%         |           5.614 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4252 | -0.4%            | 13.8%                   | 21.3%                   | 96.6%         |        0.006 |
| Q2       | 4251 | 0.0%             | 11.9%                   | 17.1%                   | 93.7%         |        0.034 |
| Q3       | 4251 | 0.0%             | 15.1%                   | 19.8%                   | 84.4%         |        0.059 |
| Q4       | 4252 | 0.0%             | 16.3%                   | 24.6%                   | 66.0%         |      649.544 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 4175 | 0.0%             | 6.1%                    | 15.1%                   | 98.1%         |            0     |
| Q2       | 4175 | 0.0%             | 6.1%                    | 15.0%                   | 99.3%         |            0     |
| Q3       | 4175 | 0.0%             | 7.7%                    | 15.3%                   | 91.8%         |            0.006 |
| Q4       | 4175 | 0.0%             | 34.1%                   | 38.9%                   | 50.0%         |          122.368 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
