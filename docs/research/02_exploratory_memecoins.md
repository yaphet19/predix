# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 16:38 UTC from 8312 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 8134 | 0.0%            | 42970.0%       | 17.3%      | 12.1%                      | 6.7%                        | 17.8%                      | 80.2%  |
| 6h        | 7170 | 0.0%            | 88064880.2%    | 17.9%      | 13.7%                      | 7.9%                        | 20.5%                      | 81.9%  |
| 24h       | 4219 | 0.0%            | 12504784372.6% | 24.0%      | 18.4%                      | 12.2%                       | 23.0%                      | 82.0%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  870 | 0.0%             | 34.3%        | 26.3%        | 37.4%  |
| ethereum |  152 | 0.0%             | 23.0%        | 36.2%        | 69.1%  |
| solana   | 3197 | 0.0%             | 13.9%        | 21.4%        | 94.7%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 2930 | 0.0%             | 9.7%                    | 20.5%                   | 94.1%         |             0 |
| PASS      |  104 | -1.4%            | 46.2%                   | 47.1%                   | 56.7%         |             0 |
| WARN      | 1180 | 0.0%             | 37.7%                   | 27.0%                   | 54.4%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 4167 | 0.0%             | 18.0%                   | 22.8%                   | 82.6%         |              0 |
| True     |   52 | -3.3%            | 50.0%                   | 34.6%                   | 26.9%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1055 | 0.0%             | 9.6%                    | 17.3%                   | 98.4%         |      0     |
| Q2       | 1055 | 0.0%             | 10.0%                   | 17.3%                   | 98.9%         |      0     |
| Q3       | 1054 | 0.0%             | 13.1%                   | 22.2%                   | 83.6%         |    648.663 |
| Q4       | 1055 | 0.0%             | 41.0%                   | 35.2%                   | 47.0%         | 283139     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1055 | 0.0%             | 4.2%                    | 11.5%                   | 87.6%         |           0.773 |
| Q2       | 1055 | -1.2%            | 14.4%                   | 31.4%                   | 86.7%         |           1.223 |
| Q3       | 1054 | 0.0%             | 23.1%                   | 14.7%                   | 80.0%         |           1.888 |
| Q4       | 1055 | -2.2%            | 32.0%                   | 34.3%                   | 73.6%         |           6.268 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1048 | -0.2%            | 14.6%                   | 22.2%                   | 96.1%         |        0.02  |
| Q2       | 1048 | 0.0%             | 18.6%                   | 18.8%                   | 89.9%         |        0.037 |
| Q3       | 1047 | 0.0%             | 23.5%                   | 27.2%                   | 76.2%         |        0.078 |
| Q4       | 1048 | 0.0%             | 17.5%                   | 24.2%                   | 66.6%         |      893.339 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1031 | 0.0%             | 6.4%                    | 18.1%                   | 98.4%         |            0     |
| Q2       | 1030 | 0.0%             | 9.0%                    | 17.4%                   | 98.8%         |            0     |
| Q3       | 1030 | 0.0%             | 17.3%                   | 17.1%                   | 75.1%         |            0.027 |
| Q4       | 1031 | -0.4%            | 37.2%                   | 41.4%                   | 53.9%         |          492.387 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
