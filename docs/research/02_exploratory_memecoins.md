# Exploratory research: newly discovered memecoins

_Generated 2026-09-19 02:39 UTC from 12138 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 11818 | 0.0%            | 316445.4%     | 16.7%      | 10.9%                      | 6.2%                        | 16.8%                      | 81.7%  |
| 6h        |  9711 | 0.0%            | 65370754.1%   | 17.7%      | 12.6%                      | 7.2%                        | 19.2%                      | 81.7%  |
| 24h       |  6274 | 0.0%            | 8939582785.5% | 23.5%      | 18.2%                      | 12.2%                       | 23.7%                      | 83.1%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     | 1328 | 0.0%             | 33.2%        | 28.0%        | 44.6%  |
| ethereum |  265 | -0.4%            | 23.8%        | 35.8%        | 76.2%  |
| solana   | 4681 | 0.0%             | 13.6%        | 21.9%        | 94.5%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 4345 | 0.0%             | 9.7%                    | 20.7%                   | 94.1%         |             0 |
| PASS      |  186 | -2.6%            | 46.8%                   | 46.2%                   | 62.4%         |             0 |
| WARN      | 1738 | 0.0%             | 36.3%                   | 29.0%                   | 58.1%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 6194 | 0.0%             | 17.8%                   | 23.5%                   | 83.8%         |              0 |
| True     |   80 | -20.8%           | 48.8%                   | 40.0%                   | 31.2%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1569 | 0.0%             | 11.7%                   | 15.7%                   | 97.8%         |      0     |
| Q2       | 1568 | 0.0%             | 9.3%                    | 16.5%                   | 99.2%         |      0     |
| Q3       | 1568 | 0.0%             | 12.7%                   | 23.7%                   | 87.1%         |    588.381 |
| Q4       | 1569 | 0.0%             | 38.9%                   | 39.1%                   | 48.5%         | 229302     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1569 | 0.0%             | 4.6%                    | 11.7%                   | 87.4%         |           0.788 |
| Q2       | 1568 | -1.0%            | 13.5%                   | 31.4%                   | 86.5%         |           1.226 |
| Q3       | 1568 | 0.0%             | 22.5%                   | 15.0%                   | 80.5%         |           1.895 |
| Q4       | 1569 | -3.6%            | 32.0%                   | 36.9%                   | 78.1%         |           6.35  |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1560 | -0.2%            | 14.2%                   | 21.5%                   | 95.7%         |        0.021 |
| Q2       | 1559 | 0.0%             | 16.4%                   | 18.7%                   | 91.5%         |        0.039 |
| Q3       | 1559 | 0.0%             | 21.6%                   | 27.5%                   | 79.6%         |        0.078 |
| Q4       | 1560 | 0.0%             | 20.8%                   | 27.9%                   | 66.3%         |      749.239 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1518 | 0.0%             | 6.7%                    | 17.3%                   | 97.8%         |            0     |
| Q2       | 1518 | 0.0%             | 8.5%                    | 16.8%                   | 99.1%         |            0     |
| Q3       | 1517 | 0.0%             | 15.9%                   | 18.5%                   | 77.4%         |            0.027 |
| Q4       | 1518 | -10.3%           | 36.2%                   | 45.5%                   | 56.1%         |          334.77  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
