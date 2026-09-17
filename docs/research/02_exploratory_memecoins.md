# Exploratory research: newly discovered memecoins

_Generated 2026-09-17 08:53 UTC from 2393 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 2010 | 0.0%            | 8.2%          | 20.4%      | 13.9%                      | 8.3%                        | 17.6%                      | 77.2%  |
| 6h        |  506 | 0.0%            | 2.7%          | 25.7%      | 16.2%                      | 8.9%                        | 19.6%                      | 60.9%  |

By chain (longest horizon available):

| chain    |   n | median ret 6h   | share +50%   | share -50%   | dead   |
|:---------|----:|:----------------|:-------------|:-------------|:-------|
| base     | 127 | 0.0%            | 20.5%        | 22.8%        | 33.9%  |
| ethereum |  64 | 0.0%            | 7.8%         | 10.9%        | 54.7%  |
| solana   | 315 | 0.0%            | 16.2%        | 20.0%        | 73.0%  |

## 2. Did the safety verdict at discovery predict the outcome (6h)?

| bucket    |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg verdict |
|:----------|----:|:----------------|:-----------------------|:-----------------------|:-------------|--------------:|
| FAIL      | 300 | 0.0%            | 9.7%                   | 18.0%                  | 73.3%        |             0 |
| PASS      |  15 | 0.0%            | 33.3%                  | 26.7%                  | 26.7%        |             0 |
| WARN      | 186 | 0.0%            | 25.8%                  | 22.0%                  | 45.2%        |             0 |
| unchecked |   5 | 0.0%            | 0.0%                   | 0.0%                   | 0.0%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg boosted0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| False    | 475 | 0.0%            | 15.8%                  | 19.6%                  | 63.4%        |              0 |
| True     |  31 | -1.1%           | 22.6%                  | 19.4%                  | 22.6%        |              1 |

## 4. Liquidity at discovery, quartiles (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |        avg liq0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       | 127 | 0.0%            | 7.1%                   | 6.3%                   | 98.4%        |     0           |
| Q2       | 126 | 0.0%            | 8.7%                   | 11.1%                  | 74.6%        |   534.425       |
| Q3       | 126 | -5.8%           | 34.1%                  | 45.2%                  | 40.5%        | 11558.7         |
| Q4       | 127 | 0.1%            | 15.0%                  | 15.7%                  | 29.9%        |     1.95608e+06 |

## 5. Buy/sell pressure in the hour before discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg bs_ratio0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       | 127 | 0.0%            | 4.7%                   | 6.3%                   | 45.7%        |           0.768 |
| Q2       | 126 | -1.4%           | 19.0%                  | 26.2%                  | 65.1%        |           1.147 |
| Q3       | 126 | 0.0%            | 18.3%                  | 11.1%                  | 68.3%        |           1.803 |
| Q4       | 127 | 0.0%            | 22.8%                  | 34.6%                  | 64.6%        |           6.05  |

## 6. Token age at discovery, quartiles in hours (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg age_h0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-------------:|
| Q1       | 124 | 0.0%            | 24.2%                  | 22.6%                  | 79.8%        |        0.045 |
| Q2       | 124 | 0.0%            | 16.1%                  | 29.0%                  | 81.5%        |        0.115 |
| Q3       | 124 | 0.0%            | 12.1%                  | 21.0%                  | 60.5%        |        0.327 |
| Q4       | 124 | 0.1%            | 13.7%                  | 7.3%                   | 25.8%        |     4739.33  |

## 7. Liquidity / fully-diluted value at discovery (6h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq_to_fdv |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------------:|
| Q1       | 120 | 0.0%            | 8.3%                   | 8.3%                   | 98.3%        |            0     |
| Q2       | 119 | 0.0%            | 8.4%                   | 10.9%                  | 60.5%        |            0.009 |
| Q3       | 119 | 0.0%            | 27.7%                  | 34.5%                  | 29.4%        |            0.336 |
| Q4       | 120 | -0.7%           | 24.2%                  | 29.2%                  | 46.7%        |         4222.03  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
