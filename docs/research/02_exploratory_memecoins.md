# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 14:32 UTC from 7973 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |    n | median return   | mean return    | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|-----:|:----------------|:---------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 7781 | 0.0%            | 44919.8%       | 17.2%      | 12.2%                      | 6.8%                        | 17.9%                      | 80.6%  |
| 6h        | 6645 | 0.0%            | 95022599.2%    | 18.0%      | 14.0%                      | 8.0%                        | 20.8%                      | 82.4%  |
| 24h       | 3872 | 0.0%            | 13585938042.1% | 24.0%      | 18.3%                      | 12.2%                       | 22.7%                      | 82.4%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     |  774 | 0.0%             | 35.1%        | 26.9%        | 37.7%  |
| ethereum |  142 | 0.0%             | 23.9%        | 38.0%        | 68.3%  |
| solana   | 2956 | 0.0%             | 13.6%        | 20.9%        | 94.8%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 2720 | 0.0%             | 9.7%                    | 20.5%                   | 94.2%         |             0 |
| PASS      |   92 | 0.0%             | 46.7%                   | 41.3%                   | 52.2%         |             0 |
| WARN      | 1055 | 0.0%             | 38.1%                   | 26.9%                   | 55.0%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 3828 | 0.0%             | 18.0%                   | 22.6%                   | 83.0%         |              0 |
| True     |   44 | -1.4%            | 45.5%                   | 31.8%                   | 25.0%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 968 | 0.0%             | 9.4%                    | 17.5%                   | 98.6%         |      0     |
| Q2       | 968 | 0.0%             | 10.0%                   | 16.6%                   | 98.9%         |      0     |
| Q3       | 968 | 0.0%             | 13.1%                   | 22.1%                   | 85.1%         |    565.747 |
| Q4       | 968 | 0.0%             | 40.7%                   | 34.7%                   | 47.0%         | 302799     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 968 | 0.0%             | 4.0%                    | 11.7%                   | 87.6%         |           0.771 |
| Q2       | 968 | -1.1%            | 14.3%                   | 30.6%                   | 87.4%         |           1.213 |
| Q3       | 968 | 0.0%             | 23.0%                   | 14.7%                   | 81.0%         |           1.878 |
| Q4       | 968 | -1.8%            | 31.9%                   | 34.0%                   | 73.6%         |           5.967 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 962 | -0.1%            | 14.7%                   | 21.8%                   | 95.9%         |        0.02  |
| Q2       | 961 | 0.0%             | 18.6%                   | 18.4%                   | 89.6%         |        0.037 |
| Q3       | 961 | 0.0%             | 23.5%                   | 26.8%                   | 76.4%         |        0.077 |
| Q4       | 962 | 0.0%             | 16.8%                   | 24.4%                   | 68.6%         |      906.817 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |   n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 946 | 0.0%             | 6.6%                    | 18.4%                   | 98.5%         |            0     |
| Q2       | 945 | 0.0%             | 8.9%                    | 16.6%                   | 98.8%         |            0     |
| Q3       | 945 | 0.0%             | 17.5%                   | 16.1%                   | 76.1%         |            0.024 |
| Q4       | 946 | -1.1%            | 36.8%                   | 42.0%                   | 54.5%         |          536.522 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
