# Exploratory research: newly discovered memecoins

_Generated 2026-09-17 07:51 UTC from 1991 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 1664 | 0.0%            | 6.8%          | 20.3%      | 13.4%                      | 7.8%                        | 17.5%                      | 74.8%  |
| 6h        |  278 | 0.0%            | -6.5%         | 30.6%      | 11.9%                      | 6.1%                        | 19.1%                      | 45.7%  |

By chain (longest horizon available):

| chain    |   n | median ret 6h   | share +50%   | share -50%   | dead   |
|:---------|----:|:----------------|:-------------|:-------------|:-------|
| base     |  72 | 0.0%            | 9.7%         | 20.8%        | 27.8%  |
| ethereum |  45 | 0.0%            | 4.4%         | 8.9%         | 42.2%  |
| solana   | 161 | -0.5%           | 14.9%        | 21.1%        | 54.7%  |

## 2. Did the safety verdict at discovery predict the outcome (6h)?

| bucket    |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg verdict |
|:----------|----:|:----------------|:-----------------------|:-----------------------|:-------------|--------------:|
| FAIL      | 171 | 0.0%            | 7.6%                   | 19.3%                  | 59.6%        |             0 |
| PASS      |  11 | 2.0%            | 27.3%                  | 18.2%                  | 18.2%        |             0 |
| WARN      |  91 | 0.0%            | 18.7%                  | 19.8%                  | 25.3%        |             0 |
| unchecked |   5 | 0.0%            | 0.0%                   | 0.0%                   | 0.0%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg boosted0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| False    | 249 | 0.0%            | 10.8%                  | 18.9%                  | 48.2%        |              0 |
| True     |  29 | -2.0%           | 20.7%                  | 20.7%                  | 24.1%        |              1 |

## 4. Liquidity at discovery, quartiles (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |        avg liq0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       |  70 | 0.0%            | 4.3%                   | 7.1%                   | 98.6%        |     0           |
| Q2       |  69 | -1.5%           | 14.5%                  | 21.7%                  | 40.6%        |  2933.31        |
| Q3       |  69 | -2.1%           | 20.3%                  | 43.5%                  | 39.1%        | 20274           |
| Q4       |  70 | 1.2%            | 8.6%                   | 4.3%                   | 4.3%         |     3.19327e+06 |

## 5. Buy/sell pressure in the hour before discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg bs_ratio0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       |  70 | 0.0%            | 7.1%                   | 8.6%                   | 21.4%        |           0.692 |
| Q2       |  69 | -0.0%           | 11.6%                  | 17.4%                  | 52.2%        |           1.069 |
| Q3       |  69 | 0.0%            | 17.4%                  | 15.9%                  | 44.9%        |           1.59  |
| Q4       |  70 | 0.0%            | 11.4%                  | 34.3%                  | 64.3%        |           4.977 |

## 6. Token age at discovery, quartiles in hours (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg age_h0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-------------:|
| Q1       |  68 | -0.1%           | 14.7%                  | 32.4%                  | 79.4%        |        0.076 |
| Q2       |  67 | 0.0%            | 9.0%                   | 26.9%                  | 64.2%        |        0.194 |
| Q3       |  67 | -0.5%           | 13.4%                  | 17.9%                  | 41.8%        |        1.936 |
| Q4       |  67 | 2.6%            | 11.9%                  | 1.5%                   | 3.0%         |     8735.22  |

## 7. Liquidity / fully-diluted value at discovery (6h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq_to_fdv |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------------:|
| Q1       |  67 | 0.0%            | 6.0%                   | 7.5%                   | 98.5%        |            0     |
| Q2       |  66 | 0.7%            | 7.6%                   | 4.5%                   | 6.1%         |            0.041 |
| Q3       |  66 | -3.6%           | 22.7%                  | 40.9%                  | 30.3%        |            0.425 |
| Q4       |  66 | -2.0%           | 13.6%                  | 27.3%                  | 37.9%        |         7675.35  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
