# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 18:43 UTC from 8898 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 8640 | 0.0%            | 432837.9%      | 17.4%      | 12.0%                      | 6.7%                        | 17.4%                      | 79.8%  |
| 6h        | 7658 | 0.0%            | 82453017.3%    | 17.7%      | 13.5%                      | 7.7%                        | 20.2%                      | 82.1%  |
| 24h       | 4644 | 0.0%            | 11377583655.1% | 23.7%      | 18.5%                      | 12.3%                       | 22.9%                      | 81.9%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  984 | 0.0%             | 33.8%        | 26.2%        | 38.8%  |
| ethereum |  169 | 0.0%             | 23.7%        | 35.5%        | 71.0%  |
| solana   | 3491 | 0.0%             | 13.9%        | 21.4%        | 94.5%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 3212 | 0.0%             | 9.8%                    | 20.1%                   | 93.8%         |             0 |
| PASS      |  132 | -1.4%            | 48.5%                   | 45.5%                   | 56.8%         |             0 |
| WARN      | 1295 | 0.0%             | 37.1%                   | 27.6%                   | 55.1%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 4586 | 0.0%             | 18.1%                   | 22.7%                   | 82.5%         |              0 |
| True     |   58 | -3.3%            | 53.4%                   | 36.2%                   | 29.3%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1161 | 0.0%             | 10.0%                   | 16.8%                   | 98.4%         |      0     |
| Q2       | 1161 | 0.0%             | 9.5%                    | 16.7%                   | 99.0%         |      0     |
| Q3       | 1161 | 0.0%             | 14.0%                   | 22.7%                   | 83.4%         |    712.012 |
| Q4       | 1161 | 0.0%             | 40.6%                   | 35.5%                   | 46.7%         | 262622     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1161 | 0.0%             | 4.2%                    | 11.5%                   | 87.3%         |           0.784 |
| Q2       | 1161 | -1.1%            | 14.0%                   | 30.7%                   | 86.7%         |           1.232 |
| Q3       | 1161 | 0.0%             | 23.4%                   | 14.9%                   | 79.4%         |           1.901 |
| Q4       | 1161 | -2.4%            | 32.3%                   | 34.6%                   | 74.1%         |           6.306 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1154 | -0.3%            | 14.3%                   | 22.1%                   | 95.9%         |        0.02  |
| Q2       | 1154 | 0.0%             | 17.5%                   | 18.1%                   | 90.2%         |        0.037 |
| Q3       | 1153 | 0.0%             | 23.9%                   | 27.1%                   | 76.6%         |        0.078 |
| Q4       | 1154 | 0.0%             | 18.7%                   | 24.9%                   | 65.6%         |      862.624 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1133 | 0.0%             | 6.5%                    | 17.9%                   | 98.4%         |            0     |
| Q2       | 1133 | 0.0%             | 8.5%                    | 16.8%                   | 98.9%         |            0     |
| Q3       | 1133 | 0.0%             | 17.9%                   | 17.7%                   | 75.1%         |            0.03  |
| Q4       | 1133 | -0.5%            | 37.0%                   | 41.5%                   | 53.3%         |          448.162 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
