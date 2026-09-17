# Exploratory research: newly discovered memecoins

_Generated 2026-09-17 01:47 UTC from 276 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |   n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 252 | 0.0%            | -3.5%         | 22.2%      | 4.0%                       | 2.0%                        | 10.7%                      | 41.3%  |

By chain (longest horizon available):

| chain    |   n | median ret 1h   | share +50%   | share -50%   | dead   |
|:---------|----:|:----------------|:-------------|:-------------|:-------|
| base     |  71 | 0.0%            | 7.0%         | 12.7%        | 18.3%  |
| ethereum |  45 | 0.0%            | 2.2%         | 4.4%         | 37.8%  |
| solana   | 136 | 0.0%            | 2.9%         | 11.8%        | 54.4%  |

## 2. Did the safety verdict at discovery predict the outcome (1h)?

| bucket    |   n | median ret 1h   | share +50% within 1h   | share -50% within 1h   | dead by 1h   |   avg verdict |
|:----------|----:|:----------------|:-----------------------|:-----------------------|:-------------|--------------:|
| FAIL      | 142 | 0.0%            | 1.4%                   | 14.1%                  | 59.9%        |             0 |
| PASS      |   9 | -0.8%           | 0.0%                   | 0.0%                   | 11.1%        |             0 |
| WARN      |  73 | 0.0%            | 8.2%                   | 6.8%                   | 17.8%        |             0 |
| unchecked |  28 | -0.2%           | 7.1%                   | 7.1%                   | 17.9%        |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (1h)

| bucket   |   n | median ret 1h   | share +50% within 1h   | share -50% within 1h   | dead by 1h   |   avg boosted0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| False    | 232 | 0.0%            | 4.3%                   | 11.2%                  | 43.5%        |              0 |
| True     |  20 | -0.8%           | 0.0%                   | 5.0%                   | 15.0%        |              1 |

## 4. Liquidity at discovery, quartiles (1h)

| bucket   |   n | median ret 1h   | share +50% within 1h   | share -50% within 1h   | dead by 1h   |        avg liq0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       |  63 | 0.0%            | 0.0%                   | 4.8%                   | 100.0%       |     0           |
| Q2       |  63 | 0.0%            | 9.5%                   | 12.7%                  | 41.3%        |  2628.59        |
| Q3       |  63 | 0.0%            | 6.3%                   | 25.4%                  | 22.2%        | 20941.2         |
| Q4       |  63 | -0.2%           | 0.0%                   | 0.0%                   | 1.6%         |     3.49036e+06 |

## 5. Buy/sell pressure in the hour before discovery (1h)

| bucket   |   n | median ret 1h   | share +50% within 1h   | share -50% within 1h   | dead by 1h   |   avg bs_ratio0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       |  63 | -0.8%           | 0.0%                   | 3.2%                   | 20.6%        |           0.708 |
| Q2       |  63 | 0.0%            | 6.3%                   | 9.5%                   | 52.4%        |           1.075 |
| Q3       |  63 | 0.0%            | 3.2%                   | 7.9%                   | 47.6%        |           1.642 |
| Q4       |  63 | 0.0%            | 6.3%                   | 22.2%                  | 44.4%        |           5.254 |

## 6. Token age at discovery, quartiles in hours (1h)

| bucket   |   n | median ret 1h   | share +50% within 1h   | share -50% within 1h   | dead by 1h   |   avg age_h0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-------------:|
| Q1       |  61 | 0.0%            | 11.5%                  | 14.8%                  | 60.7%        |        0.072 |
| Q2       |  61 | 0.0%            | 1.6%                   | 26.2%                  | 68.9%        |        0.162 |
| Q3       |  60 | 0.0%            | 3.3%                   | 3.3%                   | 40.0%        |        1.28  |
| Q4       |  61 | -0.6%           | 0.0%                   | 0.0%                   | 1.6%         |     9105.92  |

## 7. Liquidity / fully-diluted value at discovery (1h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 1h   | share +50% within 1h   | share -50% within 1h   | dead by 1h   |   avg liq_to_fdv |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------------:|
| Q1       |  60 | 0.0%            | 1.7%                   | 6.7%                   | 100.0%       |            0     |
| Q2       |  60 | -0.1%           | 0.0%                   | 0.0%                   | 11.7%        |            0.031 |
| Q3       |  59 | -1.7%           | 5.1%                   | 20.3%                  | 16.9%        |            0.406 |
| Q4       |  60 | 0.0%            | 10.0%                  | 18.3%                  | 25.0%        |         8442.78  |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
