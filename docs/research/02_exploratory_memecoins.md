# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 21:24 UTC from 9926 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 9586 | 0.0%            | 390123.4%      | 17.2%      | 11.5%                      | 6.4%                        | 17.0%                      | 80.1%  |
| 6h        | 8110 | 0.0%            | 77857607.9%    | 17.8%      | 13.3%                      | 7.6%                        | 20.2%                      | 81.7%  |
| 24h       | 5095 | 0.0%            | 10376768938.9% | 23.7%      | 18.6%                      | 12.4%                       | 23.4%                      | 81.9%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     | 1105 | 0.0%             | 33.2%        | 26.8%        | 40.6%  |
| ethereum |  191 | 0.0%             | 23.6%        | 36.1%        | 73.3%  |
| solana   | 3799 | 0.0%             | 14.1%        | 21.7%        | 94.3%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 3497 | 0.0%             | 9.9%                    | 20.3%                   | 93.9%         |             0 |
| PASS      |  155 | -2.0%            | 47.1%                   | 46.5%                   | 59.4%         |             0 |
| WARN      | 1438 | 0.0%             | 36.7%                   | 28.4%                   | 55.5%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 5024 | 0.0%             | 18.1%                   | 23.2%                   | 82.6%         |              0 |
| True     |   71 | -10.0%           | 50.7%                   | 35.2%                   | 29.6%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1274 | 0.0%             | 10.6%                   | 16.8%                   | 98.3%         |      0     |
| Q2       | 1274 | 0.0%             | 9.7%                    | 16.6%                   | 99.1%         |      0     |
| Q3       | 1273 | 0.0%             | 14.1%                   | 23.6%                   | 83.2%         |    818.296 |
| Q4       | 1274 | 0.0%             | 39.9%                   | 36.4%                   | 47.0%         | 243117     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1274 | 0.0%             | 4.3%                    | 11.4%                   | 86.7%         |           0.786 |
| Q2       | 1274 | -1.0%            | 14.4%                   | 30.7%                   | 86.5%         |           1.234 |
| Q3       | 1273 | 0.0%             | 23.4%                   | 15.3%                   | 79.3%         |           1.904 |
| Q4       | 1274 | -3.1%            | 32.2%                   | 36.0%                   | 75.0%         |           6.418 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1267 | -0.2%            | 14.4%                   | 21.9%                   | 95.7%         |        0.02  |
| Q2       | 1266 | 0.0%             | 18.1%                   | 18.3%                   | 89.7%         |        0.038 |
| Q3       | 1266 | 0.0%             | 22.4%                   | 28.5%                   | 77.8%         |        0.081 |
| Q4       | 1266 | 0.0%             | 19.8%                   | 25.3%                   | 65.0%         |      798.774 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1241 | 0.0%             | 6.5%                    | 18.2%                   | 98.2%         |            0     |
| Q2       | 1240 | 0.0%             | 8.7%                    | 16.3%                   | 99.0%         |            0     |
| Q3       | 1240 | 0.0%             | 18.5%                   | 19.5%                   | 75.0%         |            0.036 |
| Q4       | 1241 | -1.1%            | 36.1%                   | 41.9%                   | 53.4%         |          409.268 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
