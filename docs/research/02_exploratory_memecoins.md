# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 23:28 UTC from 24178 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return         | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 23660 | 0.0%            | 4362943859296887.0% | 16.9%      | 10.3%                      | 6.0%                        | 15.5%                      | 83.9%  |
| 6h        | 21444 | 0.0%            | 29626110.4%         | 16.8%      | 11.2%                      | 6.6%                        | 17.5%                      | 85.0%  |
| 24h       | 17158 | 0.0%            | 5843283910.1%       | 19.4%      | 14.2%                      | 9.4%                        | 20.7%                      | 85.0%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  3155 | 0.0%             | 26.0%        | 25.5%        | 41.3%  |
| ethereum |   526 | -0.8%            | 27.2%        | 36.5%        | 77.6%  |
| solana   | 13477 | 0.0%             | 10.9%        | 18.9%        | 95.5%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|------:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 11161 | 0.0%             | 8.2%                    | 18.8%                   | 95.0%         |             0 |
| PASS      |  2063 | 0.0%             | 13.8%                   | 21.7%                   | 91.9%         |             0 |
| WARN      |  3929 | 0.0%             | 31.5%                   | 25.6%                   | 53.1%         |             0 |
| unchecked |     5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 17002 | 0.0%             | 14.0%                   | 20.5%                   | 85.5%         |              0 |
| True     |   156 | -14.6%           | 36.5%                   | 36.5%                   | 33.3%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |      avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| Q1       | 4290 | 0.0%             | 8.8%                    | 14.3%                   | 98.1%         |   0           |
| Q2       | 4289 | 0.0%             | 6.7%                    | 14.6%                   | 99.3%         |   0           |
| Q3       | 4289 | 0.0%             | 7.2%                    | 15.6%                   | 94.4%         | 105.521       |
| Q4       | 4290 | 0.0%             | 34.1%                   | 38.2%                   | 48.2%         |   1.93644e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 4290 | 0.0%             | 3.6%                    | 11.3%                   | 91.5%         |           0.812 |
| Q2       | 4289 | -0.7%            | 11.4%                   | 27.6%                   | 89.0%         |           1.245 |
| Q3       | 4289 | 0.0%             | 16.1%                   | 11.3%                   | 81.0%         |           1.896 |
| Q4       | 4290 | -2.3%            | 25.7%                   | 32.6%                   | 78.5%         |           5.604 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4265 | -0.4%            | 13.8%                   | 21.3%                   | 96.6%         |        0.006 |
| Q2       | 4264 | 0.0%             | 11.8%                   | 17.0%                   | 93.7%         |        0.034 |
| Q3       | 4264 | 0.0%             | 15.2%                   | 20.1%                   | 84.3%         |        0.06  |
| Q4       | 4264 | 0.0%             | 16.3%                   | 24.7%                   | 65.7%         |      650.132 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 4188 | 0.0%             | 6.1%                    | 15.1%                   | 98.1%         |            0     |
| Q2       | 4188 | 0.0%             | 6.1%                    | 14.9%                   | 99.3%         |            0     |
| Q3       | 4187 | 0.0%             | 7.8%                    | 15.4%                   | 91.3%         |            0.007 |
| Q4       | 4188 | 0.0%             | 33.9%                   | 39.3%                   | 50.0%         |          121.992 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
