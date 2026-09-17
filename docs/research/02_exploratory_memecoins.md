# Exploratory research: newly discovered memecoins

_Generated 2026-09-17 13:00 UTC from 3560 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 3272 | 0.0%            | 5.7%          | 18.7%      | 13.4%                      | 7.9%                        | 17.6%                      | 80.3%  |
| 6h        | 1705 | 0.0%            | 9606.0%       | 21.5%      | 15.3%                      | 8.9%                        | 20.8%                      | 77.6%  |

By chain (longest horizon available):

| chain    |    n | median ret 6h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:----------------|:-------------|:-------------|:-------|
| base     |  361 | 0.0%            | 33.0%        | 26.3%        | 37.7%  |
| ethereum |   90 | 0.0%            | 14.4%        | 24.4%        | 57.8%  |
| solana   | 1254 | 0.0%            | 10.3%        | 18.9%        | 90.5%  |

## 2. Did the safety verdict at discovery predict the outcome (6h)?

| bucket    |    n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg verdict |
|:----------|-----:|:----------------|:-----------------------|:-----------------------|:-------------|--------------:|
| FAIL      | 1130 | 0.0%            | 6.8%                   | 18.7%                  | 90.3%        |             0 |
| PASS      |   45 | 5.1%            | 42.2%                  | 28.9%                  | 35.6%        |             0 |
| WARN      |  525 | 0.0%            | 31.4%                  | 24.8%                  | 54.7%        |             0 |
| unchecked |    5 | 0.0%            | 0.0%                   | 0.0%                   | 0.0%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (6h)

| bucket   |    n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg boosted0 |
|:---------|-----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| False    | 1671 | 0.0%            | 15.2%                  | 20.8%                  | 78.7%        |              0 |
| True     |   34 | -1.7%           | 20.6%                  | 20.6%                  | 23.5%        |              1 |

## 4. Liquidity at discovery, quartiles (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------:|
| Q1       | 427 | 0.0%            | 3.5%                   | 13.8%                  | 98.8%        |       0    |
| Q2       | 426 | 0.0%            | 5.4%                   | 11.3%                  | 98.6%        |       0    |
| Q3       | 426 | 0.0%            | 16.7%                  | 30.3%                  | 70.4%        |    2287.18 |
| Q4       | 426 | 1.0%            | 35.7%                  | 27.7%                  | 42.5%        |  634344    |

## 5. Buy/sell pressure in the hour before discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg bs_ratio0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       | 427 | 0.0%            | 2.3%                   | 7.0%                   | 79.4%        |           0.783 |
| Q2       | 426 | -1.9%           | 15.0%                  | 27.7%                  | 83.3%        |           1.178 |
| Q3       | 426 | 0.0%            | 13.6%                  | 15.0%                  | 79.8%        |           1.821 |
| Q4       | 426 | 0.0%            | 30.3%                  | 33.3%                  | 67.8%        |           6.07  |

## 6. Token age at discovery, quartiles in hours (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg age_h0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-------------:|
| Q1       | 424 | 0.0%            | 19.6%                  | 20.5%                  | 85.8%        |        0.024 |
| Q2       | 423 | 0.0%            | 18.2%                  | 20.1%                  | 85.3%        |        0.054 |
| Q3       | 423 | 0.0%            | 13.5%                  | 27.9%                  | 81.1%        |        0.119 |
| Q4       | 423 | 0.0%            | 10.2%                  | 15.1%                  | 60.0%        |     1709     |

## 7. Liquidity / fully-diluted value at discovery (6h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq_to_fdv |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------------:|
| Q1       | 411 | 0.0%            | 3.9%                   | 14.4%                  | 98.8%        |            0     |
| Q2       | 411 | 0.0%            | 5.8%                   | 12.7%                  | 98.3%        |            0     |
| Q3       | 411 | 0.0%            | 19.2%                  | 23.1%                  | 58.4%        |            0.086 |
| Q4       | 411 | 0.0%            | 34.5%                  | 36.0%                  | 51.8%        |         1233.55  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
