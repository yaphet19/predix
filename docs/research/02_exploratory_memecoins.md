# Exploratory research: newly discovered memecoins

_Generated 2026-09-17 11:59 UTC from 3272 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 3064 | 0.0%            | 7.3%          | 19.1%      | 13.3%                      | 7.9%                        | 17.0%                      | 80.4%  |
| 6h        | 1371 | 0.0%            | 11943.5%      | 21.7%      | 15.5%                      | 9.0%                        | 21.1%                      | 74.8%  |

By chain (longest horizon available):

| chain    |   n | median ret 6h   | share +50%   | share -50%   | dead   |
|:---------|----:|:----------------|:-------------|:-------------|:-------|
| base     | 306 | 0.0%            | 31.7%        | 25.5%        | 35.3%  |
| ethereum |  82 | 0.0%            | 11.0%        | 19.5%        | 56.1%  |
| solana   | 983 | 0.0%            | 10.8%        | 19.8%        | 88.6%  |

## 2. Did the safety verdict at discovery predict the outcome (6h)?

| bucket    |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg verdict |
|:----------|----:|:----------------|:-----------------------|:-----------------------|:-------------|--------------:|
| FAIL      | 881 | 0.0%            | 7.0%                   | 19.1%                  | 88.4%        |             0 |
| PASS      |  35 | 2.8%            | 40.0%                  | 31.4%                  | 34.3%        |             0 |
| WARN      | 450 | 0.0%            | 30.2%                  | 24.4%                  | 52.0%        |             0 |
| unchecked |   5 | 0.0%            | 0.0%                   | 0.0%                   | 0.0%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (6h)

| bucket   |    n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg boosted0 |
|:---------|-----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| False    | 1337 | 0.0%            | 15.3%                  | 21.1%                  | 76.1%        |              0 |
| True     |   34 | -1.7%           | 20.6%                  | 20.6%                  | 23.5%        |              1 |

## 4. Liquidity at discovery, quartiles (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------:|
| Q1       | 343 | 0.0%            | 4.1%                   | 12.8%                  | 98.8%        |       0    |
| Q2       | 343 | 0.0%            | 5.5%                   | 12.5%                  | 98.3%        |       0    |
| Q3       | 342 | -0.0%           | 21.6%                  | 34.8%                  | 63.5%        |    3517.06 |
| Q4       | 343 | 1.4%            | 30.6%                  | 24.2%                  | 38.5%        |  778681    |

## 5. Buy/sell pressure in the hour before discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg bs_ratio0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       | 343 | 0.0%            | 2.9%                   | 6.4%                   | 74.6%        |           0.782 |
| Q2       | 343 | -2.5%           | 14.6%                  | 28.9%                  | 83.4%        |           1.168 |
| Q3       | 342 | 0.0%            | 15.2%                  | 16.4%                  | 76.0%        |           1.796 |
| Q4       | 343 | 0.0%            | 29.2%                  | 32.7%                  | 65.0%        |           6.269 |

## 6. Token age at discovery, quartiles in hours (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg age_h0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-------------:|
| Q1       | 340 | 0.0%            | 24.1%                  | 21.5%                  | 79.1%        |        0.029 |
| Q2       | 340 | 0.0%            | 16.2%                  | 20.6%                  | 83.8%        |        0.067 |
| Q3       | 340 | 0.0%            | 11.2%                  | 30.0%                  | 83.5%        |        0.14  |
| Q4       | 340 | 0.0%            | 10.9%                  | 12.9%                  | 54.7%        |     1959.21  |

## 7. Liquidity / fully-diluted value at discovery (6h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq_to_fdv |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------------:|
| Q1       | 330 | 0.0%            | 4.2%                   | 13.3%                  | 98.8%        |            0     |
| Q2       | 330 | 0.0%            | 6.4%                   | 13.9%                  | 98.2%        |            0     |
| Q3       | 329 | 0.0%            | 21.3%                  | 26.1%                  | 48.9%        |            0.128 |
| Q4       | 330 | 0.0%            | 32.4%                  | 34.2%                  | 49.4%        |         1536.06  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
