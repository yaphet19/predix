# Exploratory research: newly discovered memecoins

_Generated 2026-09-17 04:49 UTC from 995 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |   n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|----:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 777 | 0.0%            | 8.6%          | 22.4%      | 12.7%                      | 7.5%                        | 15.7%                      | 63.6%  |
| 6h        | 201 | 0.0%            | -7.4%         | 34.3%      | 9.5%                       | 4.5%                        | 16.4%                      | 39.8%  |

By chain (longest horizon available):

| chain    |   n | median ret 6h   | share +50%   | share -50%   | dead   |
|:---------|----:|:----------------|:-------------|:-------------|:-------|
| base     |  60 | 0.0%            | 6.7%         | 18.3%        | 25.0%  |
| ethereum |  42 | 0.0%            | 2.4%         | 7.1%         | 40.5%  |
| solana   |  99 | -0.4%           | 14.1%        | 19.2%        | 48.5%  |

## 2. Did the safety verdict at discovery predict the outcome (6h)?

| bucket    |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg verdict |
|:----------|----:|:----------------|:-----------------------|:-----------------------|:-------------|--------------:|
| FAIL      | 116 | 0.0%            | 6.9%                   | 19.8%                  | 55.2%        |             0 |
| PASS      |   9 | 2.0%            | 11.1%                  | 0.0%                   | 11.1%        |             0 |
| WARN      |  71 | 0.0%            | 14.1%                  | 14.1%                  | 21.1%        |             0 |
| unchecked |   5 | 0.0%            | 0.0%                   | 0.0%                   | 0.0%         |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg boosted0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|---------------:|
| False    | 181 | 0.0%            | 8.8%                   | 16.6%                  | 42.5%        |              0 |
| True     |  20 | -0.9%           | 15.0%                  | 15.0%                  | 15.0%        |              1 |

## 4. Liquidity at discovery, quartiles (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |        avg liq0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       |  51 | 0.0%            | 5.9%                   | 7.8%                   | 100.0%       |     0           |
| Q2       |  50 | -1.1%           | 14.0%                  | 34.0%                  | 32.0%        |  5190.67        |
| Q3       |  50 | 0.0%            | 14.0%                  | 24.0%                  | 26.0%        | 43432.1         |
| Q4       |  50 | 0.9%            | 4.0%                   | 0.0%                   | 0.0%         |     4.22677e+06 |

## 5. Buy/sell pressure in the hour before discovery (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg bs_ratio0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|----------------:|
| Q1       |  51 | 0.0%            | 5.9%                   | 2.0%                   | 19.6%        |           0.661 |
| Q2       |  50 | 0.0%            | 12.0%                  | 20.0%                  | 44.0%        |           1.049 |
| Q3       |  50 | 0.0%            | 12.0%                  | 14.0%                  | 44.0%        |           1.538 |
| Q4       |  50 | 0.0%            | 8.0%                   | 30.0%                  | 52.0%        |           5.091 |

## 6. Token age at discovery, quartiles in hours (6h)

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg age_h0 |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-------------:|
| Q1       |  48 | 0.0%            | 14.6%                  | 35.4%                  | 81.2%        |        0.099 |
| Q2       |  48 | 0.0%            | 4.2%                   | 22.9%                  | 43.8%        |        0.276 |
| Q3       |  48 | 0.0%            | 18.8%                  | 10.4%                  | 41.7%        |       14.13  |
| Q4       |  48 | 2.8%            | 2.1%                   | 0.0%                   | 0.0%         |    11559.4   |

## 7. Liquidity / fully-diluted value at discovery (6h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 6h   | share +50% within 6h   | share -50% within 6h   | dead by 6h   |   avg liq_to_fdv |
|:---------|----:|:----------------|:-----------------------|:-----------------------|:-------------|-----------------:|
| Q1       |  48 | 0.0%            | 6.2%                   | 8.3%                   | 91.7%        |            0     |
| Q2       |  48 | 1.8%            | 4.2%                   | 0.0%                   | 2.1%         |            0.035 |
| Q3       |  48 | -0.5%           | 18.8%                  | 33.3%                  | 22.9%        |            0.361 |
| Q4       |  48 | 0.0%            | 10.4%                  | 27.1%                  | 33.3%        |        10553.1   |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
