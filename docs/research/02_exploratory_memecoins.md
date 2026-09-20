# Exploratory research: newly discovered memecoins

_Generated 2026-09-20 15:52 UTC from 20704 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 20276 | 0.0%            | 185791.3%     | 16.9%      | 10.5%                      | 6.0%                        | 15.5%                      | 83.6%  |
| 6h        | 18008 | 0.0%            | 35252789.5%   | 16.7%      | 11.5%                      | 6.7%                        | 17.8%                      | 84.3%  |
| 24h       | 17009 | 0.0%            | 5894471424.4% | 19.4%      | 14.2%                      | 9.4%                        | 20.5%                      | 85.3%  |

By chain (longest horizon available):

| chain    |     n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|------:|:-----------------|:-------------|:-------------|:-------|
| base     |  3135 | 0.0%             | 26.0%        | 25.6%        | 41.3%  |
| ethereum |   510 | -0.9%            | 27.8%        | 37.5%        | 78.0%  |
| solana   | 13364 | 0.0%             | 10.9%        | 18.7%        | 95.9%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|------:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 11064 | 0.0%             | 8.2%                    | 18.6%                   | 95.3%         |             0 |
| PASS      |  2051 | 0.0%             | 13.7%                   | 21.5%                   | 92.1%         |             0 |
| WARN      |  3889 | 0.0%             | 31.6%                   | 25.4%                   | 53.3%         |             0 |
| unchecked |     5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |     n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|------:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 16877 | 0.0%             | 14.0%                   | 20.4%                   | 85.7%         |              0 |
| True     |   132 | -13.6%           | 41.7%                   | 34.1%                   | 31.1%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |     avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4253 | 0.0%             | 8.8%                    | 14.3%                   | 98.1%         |  0           |
| Q2       | 4252 | 0.0%             | 6.7%                    | 14.6%                   | 99.4%         |  0           |
| Q3       | 4252 | 0.0%             | 7.3%                    | 15.7%                   | 95.7%         | 77.966       |
| Q4       | 4252 | 0.0%             | 34.1%                   | 37.5%                   | 48.0%         |  1.95233e+06 |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 4253 | 0.0%             | 3.6%                    | 11.2%                   | 91.9%         |           0.812 |
| Q2       | 4252 | -0.6%            | 11.2%                   | 27.1%                   | 89.6%         |           1.246 |
| Q3       | 4252 | 0.0%             | 16.3%                   | 11.2%                   | 81.2%         |           1.9   |
| Q4       | 4252 | -2.3%            | 25.7%                   | 32.5%                   | 78.5%         |           5.622 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 4227 | -0.4%            | 13.7%                   | 21.3%                   | 96.6%         |        0.006 |
| Q2       | 4227 | 0.0%             | 11.8%                   | 17.1%                   | 93.8%         |        0.034 |
| Q3       | 4227 | 0.0%             | 15.0%                   | 19.7%                   | 84.6%         |        0.059 |
| Q4       | 4227 | 0.0%             | 16.5%                   | 24.5%                   | 66.4%         |      634.851 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 4151 | 0.0%             | 6.1%                    | 15.2%                   | 98.1%         |            0     |
| Q2       | 4151 | 0.0%             | 6.1%                    | 15.0%                   | 99.3%         |            0     |
| Q3       | 4151 | 0.0%             | 7.6%                    | 15.1%                   | 92.3%         |            0.006 |
| Q4       | 4151 | 0.0%             | 34.2%                   | 38.8%                   | 50.2%         |          123.068 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
