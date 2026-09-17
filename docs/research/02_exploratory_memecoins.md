# Exploratory research: newly discovered memecoins

_Generated 2026-09-17 09:55 UTC from 2706 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 2412 | 0.0%            | 8.6%          | 20.5%      | 13.9%                      | 8.3%                        | 17.5%                      | 78.7%  |
| 6h        |  792 | 0.0%            | 6.7%          | 25.0%      | 15.8%                      | 9.2%                        | 19.7%                      | 66.9%  |

By chain (longest horizon available):

| chain    |   n | median ret 6h   | share +50%   | share -50%   | dead   |
|:---------|----:|:----------------|:-------------|:-------------|:-------|
| base     | 200 | 0.0%            | 24.5%        | 23.5%        | 33.0%  |
| ethereum |  69 | 0.0%            | 7.2%         | 11.6%        | 52.2%  |
| solana   | 523 | 0.0%            | 13.6%        | 19.3%        | 81.8%  |

## 2. Did the safety verdict at discovery predict the outcome (6h)?

| bucket    |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg verdict |
|:----------|----:|:----------------|:-----------------------|:-----------------------|:-------------|--------------:|
| FAIL      | 465 | 0.0%            | 8.0%                   | 17.8%                  | 81.5%        |             0 |
| PASS      |  22 | 3.1%            | 31.8%                  | 27.3%                  | 27.3%        |             0 |
| WARN      | 300 | 0.0%            | 27.0%                  | 22.3%                  | 48.3%        |             0 |
| unchecked |   5 | 0.0%            | 0.0%                   | 0.0%                   | 0.0%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg boosted0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| False    | 760 | 0.0%            | 15.5%                  | 19.7%                  | 68.8%        |              0 |
| True     |  32 | -1.5%           | 21.9%                  | 18.8%                  | 21.9%        |              1 |

## 4. Liquidity at discovery, quartiles (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |       avg liq0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| Q1       | 198 | 0.0%            | 3.5%                   | 8.1%                   | 99.0%        |    0           |
| Q2       | 198 | 0.0%            | 7.1%                   | 14.6%                  | 97.5%        |   26.911       |
| Q3       | 198 | -1.2%           | 31.8%                  | 39.9%                  | 35.4%        | 8693.07        |
| Q4       | 198 | 0.2%            | 20.7%                  | 16.2%                  | 35.9%        |    1.29382e+06 |

## 5. Buy/sell pressure in the hour before discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg bs_ratio0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       | 198 | 0.0%            | 4.5%                   | 6.6%                   | 59.6%        |           0.801 |
| Q2       | 198 | -2.0%           | 16.7%                  | 26.3%                  | 73.7%        |           1.16  |
| Q3       | 198 | 0.0%            | 17.7%                  | 14.6%                  | 70.7%        |           1.813 |
| Q4       | 198 | 0.0%            | 24.2%                  | 31.3%                  | 63.6%        |           6.259 |

## 6. Token age at discovery, quartiles in hours (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg age_h0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-------------:|
| Q1       | 196 | 0.0%            | 24.0%                  | 20.9%                  | 74.5%        |        0.036 |
| Q2       | 195 | 0.0%            | 16.4%                  | 23.6%                  | 84.6%        |        0.089 |
| Q3       | 195 | 0.0%            | 10.3%                  | 25.1%                  | 76.9%        |        0.187 |
| Q4       | 196 | 0.0%            | 13.3%                  | 10.2%                  | 34.7%        |     3212.4   |

## 7. Liquidity / fully-diluted value at discovery (6h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq_to_fdv |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------------:|
| Q1       | 190 | 0.0%            | 5.3%                   | 8.9%                   | 98.9%        |            0     |
| Q2       | 190 | 0.0%            | 6.3%                   | 12.6%                  | 84.7%        |            0.001 |
| Q3       | 189 | 0.0%            | 24.9%                  | 32.8%                  | 30.2%        |            0.286 |
| Q4       | 190 | 0.0%            | 29.5%                  | 27.9%                  | 48.4%        |         2667.05  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
