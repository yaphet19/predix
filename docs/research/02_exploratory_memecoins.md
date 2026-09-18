# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 22:28 UTC from 10449 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 9968 | 0.0%            | 375172.7%     | 17.1%      | 11.4%                      | 6.4%                        | 16.9%                      | 80.2%  |
| 6h        | 8281 | 0.0%            | 76249873.2%   | 17.9%      | 13.3%                      | 7.6%                        | 20.1%                      | 81.6%  |
| 24h       | 5385 | 0.0%            | 9823808973.8% | 23.6%      | 18.5%                      | 12.4%                       | 23.3%                      | 82.2%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     | 1167 | 0.0%             | 32.9%        | 26.8%        | 42.1%  |
| ethereum |  222 | 0.0%             | 23.0%        | 34.7%        | 75.2%  |
| solana   | 3996 | 0.0%             | 14.1%        | 21.7%        | 94.3%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 3693 | 0.0%             | 10.0%                   | 20.3%                   | 93.8%         |             0 |
| PASS      |  163 | -2.0%            | 47.2%                   | 45.4%                   | 60.7%         |             0 |
| WARN      | 1524 | 0.0%             | 36.3%                   | 28.3%                   | 56.6%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 5308 | 0.0%             | 18.1%                   | 23.1%                   | 83.0%         |              0 |
| True     |   77 | -15.2%           | 50.6%                   | 37.7%                   | 29.9%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1347 | 0.0%             | 10.4%                   | 16.3%                   | 98.2%         |       0    |
| Q2       | 1346 | 0.0%             | 9.7%                    | 16.2%                   | 99.1%         |       0    |
| Q3       | 1346 | 0.0%             | 14.4%                   | 23.5%                   | 84.0%         |     764.32 |
| Q4       | 1346 | 0.0%             | 39.6%                   | 37.4%                   | 47.4%         |  262584    |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1347 | 0.0%             | 4.4%                    | 11.6%                   | 86.8%         |           0.785 |
| Q2       | 1346 | -0.8%            | 14.0%                   | 30.4%                   | 86.7%         |           1.228 |
| Q3       | 1346 | 0.0%             | 23.6%                   | 15.2%                   | 79.4%         |           1.902 |
| Q4       | 1346 | -3.4%            | 32.1%                   | 36.2%                   | 75.9%         |           6.451 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1339 | -0.2%            | 14.6%                   | 21.6%                   | 95.7%         |        0.021 |
| Q2       | 1339 | 0.0%             | 17.9%                   | 18.1%                   | 90.0%         |        0.039 |
| Q3       | 1338 | 0.0%             | 21.7%                   | 28.3%                   | 78.6%         |        0.082 |
| Q4       | 1339 | 0.0%             | 20.2%                   | 25.9%                   | 65.3%         |      785.207 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1306 | 0.0%             | 6.5%                    | 17.9%                   | 98.2%         |            0     |
| Q2       | 1305 | 0.0%             | 8.7%                    | 16.2%                   | 99.1%         |            0     |
| Q3       | 1305 | 0.0%             | 18.5%                   | 19.2%                   | 75.2%         |            0.034 |
| Q4       | 1306 | -2.1%            | 36.0%                   | 42.9%                   | 54.1%         |          388.952 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
