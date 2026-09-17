# Exploratory research: newly discovered memecoins

_Generated 2026-09-17 14:03 UTC from 3788 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 3577 | 0.0%            | 17.3%         | 18.6%      | 13.5%                      | 7.8%                        | 17.9%                      | 80.6%  |
| 6h        | 2052 | 0.0%            | 7982.2%       | 21.0%      | 15.4%                      | 9.1%                        | 20.4%                      | 79.7%  |

By chain (longest horizon available):

| chain    |    n | median ret 6h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:----------------|:-------------|:-------------|:-------|
| base     |  411 | 0.0%            | 35.0%        | 27.5%        | 38.7%  |
| ethereum |   95 | 0.0%            | 16.8%        | 28.4%        | 60.0%  |
| solana   | 1546 | 0.0%            | 10.0%        | 18.0%        | 91.8%  |

## 2. Did the safety verdict at discovery predict the outcome (6h)?

| bucket    |    n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg verdict |
|:----------|-----:|:----------------|:-----------------------|:-----------------------|:-------------|--------------:|
| FAIL      | 1397 | 0.0%            | 6.8%                   | 18.3%                  | 91.8%        |             0 |
| PASS      |   55 | 6.7%            | 45.5%                  | 23.6%                  | 34.5%        |             0 |
| WARN      |  595 | 0.0%            | 32.8%                  | 25.2%                  | 56.0%        |             0 |
| unchecked |    5 | 0.0%            | 0.0%                   | 0.0%                   | 0.0%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (6h)

| bucket   |    n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg boosted0 |
|:---------|-----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| False    | 2018 | 0.0%            | 15.3%                  | 20.4%                  | 80.6%        |              0 |
| True     |   34 | -1.7%           | 20.6%                  | 20.6%                  | 23.5%        |              1 |

## 4. Liquidity at discovery, quartiles (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------:|
| Q1       | 513 | 0.0%            | 3.5%                   | 13.8%                  | 98.8%        |       0    |
| Q2       | 513 | 0.0%            | 5.8%                   | 11.9%                  | 98.4%        |       0    |
| Q3       | 513 | 0.0%            | 13.8%                  | 27.7%                  | 79.3%        |    1357.34 |
| Q4       | 513 | 1.4%            | 38.2%                  | 28.1%                  | 42.1%        |  533138    |

## 5. Buy/sell pressure in the hour before discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg bs_ratio0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       | 513 | 0.0%            | 3.3%                   | 6.8%                   | 82.1%        |           0.783 |
| Q2       | 513 | -1.8%           | 14.6%                  | 28.5%                  | 84.8%        |           1.193 |
| Q3       | 513 | 0.0%            | 14.2%                  | 13.3%                  | 80.3%        |           1.849 |
| Q4       | 513 | -0.1%           | 29.2%                  | 32.9%                  | 71.5%        |           6.035 |

## 6. Token age at discovery, quartiles in hours (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg age_h0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-------------:|
| Q1       | 510 | 0.0%            | 16.9%                  | 20.4%                  | 88.8%        |        0.023 |
| Q2       | 510 | 0.0%            | 18.4%                  | 18.4%                  | 86.3%        |        0.045 |
| Q3       | 510 | 0.0%            | 16.3%                  | 27.1%                  | 81.2%        |        0.102 |
| Q4       | 510 | 0.0%            | 10.0%                  | 16.1%                  | 64.1%        |     1418.3   |

## 7. Liquidity / fully-diluted value at discovery (6h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq_to_fdv |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------------:|
| Q1       | 497 | 0.0%            | 4.2%                   | 14.7%                  | 98.8%        |            0     |
| Q2       | 497 | 0.0%            | 5.8%                   | 11.9%                  | 98.4%        |            0     |
| Q3       | 496 | 0.0%            | 16.9%                  | 18.3%                  | 65.1%        |            0.057 |
| Q4       | 497 | 0.0%            | 36.4%                  | 39.2%                  | 53.9%        |         1020.28  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
