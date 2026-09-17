# Exploratory research: newly discovered memecoins

_Generated 2026-09-17 10:58 UTC from 3064 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 2752 | 0.0%            | 8.0%          | 19.8%      | 13.6%                      | 8.1%                        | 17.0%                      | 79.3%  |
| 6h        | 1038 | 0.0%            | 3.2%          | 23.2%      | 16.5%                      | 9.3%                        | 22.3%                      | 70.1%  |

By chain (longest horizon available):

| chain    |   n | median ret 6h   | share +50%   | share -50%   | dead   |
|:---------|----:|:----------------|:-------------|:-------------|:-------|
| base     | 255 | 0.0%            | 28.6%        | 23.9%        | 33.7%  |
| ethereum |  75 | 0.0%            | 9.3%         | 16.0%        | 54.7%  |
| solana   | 708 | 0.0%            | 12.9%        | 22.3%        | 84.9%  |

## 2. Did the safety verdict at discovery predict the outcome (6h)?

| bucket    |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg verdict |
|:----------|----:|:----------------|:-----------------------|:-----------------------|:-------------|--------------:|
| FAIL      | 621 | 0.0%            | 8.2%                   | 21.1%                  | 84.5%        |             0 |
| PASS      |  26 | -0.3%           | 26.9%                  | 38.5%                  | 38.5%        |             0 |
| WARN      | 386 | 0.0%            | 29.3%                  | 23.3%                  | 50.0%        |             0 |
| unchecked |   5 | 0.0%            | 0.0%                   | 0.0%                   | 0.0%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (6h)

| bucket   |    n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg boosted0 |
|:---------|-----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| False    | 1005 | 0.0%            | 16.3%                  | 22.4%                  | 71.7%        |              0 |
| True     |   33 | -1.3%           | 21.2%                  | 18.2%                  | 21.2%        |              1 |

## 4. Liquidity at discovery, quartiles (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |       avg liq0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| Q1       | 260 | 0.0%            | 4.6%                   | 13.5%                  | 98.5%        |    0           |
| Q2       | 259 | 0.0%            | 6.6%                   | 14.7%                  | 98.5%        |    0           |
| Q3       | 259 | -0.2%           | 32.0%                  | 38.2%                  | 44.8%        | 6570.29        |
| Q4       | 260 | 0.5%            | 22.7%                  | 22.7%                  | 38.8%        |    1.00533e+06 |

## 5. Buy/sell pressure in the hour before discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg bs_ratio0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       | 260 | 0.0%            | 3.8%                   | 6.9%                   | 66.2%        |           0.816 |
| Q2       | 259 | -7.6%           | 17.8%                  | 32.8%                  | 78.4%        |           1.19  |
| Q3       | 259 | 0.0%            | 17.8%                  | 16.2%                  | 72.2%        |           1.84  |
| Q4       | 260 | 0.0%            | 26.5%                  | 33.1%                  | 63.8%        |           6.729 |

## 6. Token age at discovery, quartiles in hours (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg age_h0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-------------:|
| Q1       | 257 | 0.0%            | 27.2%                  | 24.5%                  | 72.4%        |        0.034 |
| Q2       | 257 | 0.0%            | 16.0%                  | 22.2%                  | 86.8%        |        0.078 |
| Q3       | 257 | 0.0%            | 10.5%                  | 30.7%                  | 80.9%        |        0.159 |
| Q4       | 257 | 0.0%            | 12.8%                  | 12.5%                  | 42.8%        |     2587.78  |

## 7. Liquidity / fully-diluted value at discovery (6h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq_to_fdv |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------------:|
| Q1       | 248 | 0.0%            | 5.6%                   | 15.3%                  | 98.4%        |            0     |
| Q2       | 248 | 0.0%            | 6.9%                   | 14.1%                  | 95.6%        |            0     |
| Q3       | 247 | 0.0%            | 24.7%                  | 31.6%                  | 30.8%        |            0.228 |
| Q4       | 248 | 0.0%            | 31.9%                  | 32.3%                  | 50.4%        |         2043.59  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
