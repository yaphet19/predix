# Exploratory research: newly discovered memecoins

_Generated 2026-09-18 23:31 UTC from 10945 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 10449 | 0.0%            | 357902.3%     | 17.1%      | 11.3%                      | 6.3%                        | 16.8%                      | 80.5%  |
| 6h        |  8606 | 0.0%            | 73764279.9%   | 18.0%      | 13.2%                      | 7.5%                        | 19.8%                      | 81.3%  |
| 24h       |  5537 | 0.0%            | 9554229557.7% | 23.7%      | 18.6%                      | 12.5%                       | 23.7%                      | 82.2%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     | 1202 | 0.0%             | 32.9%        | 27.2%        | 42.7%  |
| ethereum |  235 | 0.0%             | 23.8%        | 35.7%        | 74.9%  |
| solana   | 4100 | 0.0%             | 14.2%        | 22.0%        | 94.3%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 3801 | 0.0%             | 10.1%                   | 20.7%                   | 93.8%         |             0 |
| PASS      |  167 | -3.0%            | 47.3%                   | 46.1%                   | 61.7%         |             0 |
| WARN      | 1564 | 0.0%             | 36.3%                   | 28.6%                   | 56.7%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 5460 | 0.0%             | 18.2%                   | 23.5%                   | 83.0%         |              0 |
| True     |   77 | -15.2%           | 50.6%                   | 37.7%                   | 29.9%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1385 | 0.0%             | 10.9%                   | 16.2%                   | 98.1%         |      0     |
| Q2       | 1384 | 0.0%             | 9.7%                    | 16.5%                   | 99.1%         |      0     |
| Q3       | 1384 | 0.0%             | 14.5%                   | 24.1%                   | 84.2%         |    760.486 |
| Q4       | 1384 | 0.0%             | 39.5%                   | 37.9%                   | 47.6%         | 256377     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1385 | 0.0%             | 4.6%                    | 11.6%                   | 86.6%         |           0.786 |
| Q2       | 1384 | -1.0%            | 14.0%                   | 30.9%                   | 86.7%         |           1.229 |
| Q3       | 1384 | 0.0%             | 23.8%                   | 15.3%                   | 79.1%         |           1.902 |
| Q4       | 1384 | -3.6%            | 32.2%                   | 36.9%                   | 76.5%         |           6.47  |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1377 | -0.2%            | 14.5%                   | 21.9%                   | 95.6%         |        0.021 |
| Q2       | 1377 | 0.0%             | 17.9%                   | 18.1%                   | 90.1%         |        0.039 |
| Q3       | 1376 | 0.0%             | 22.0%                   | 28.6%                   | 78.3%         |        0.083 |
| Q4       | 1377 | 0.0%             | 20.5%                   | 26.7%                   | 65.7%         |      800.769 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1342 | 0.0%             | 6.8%                    | 18.2%                   | 98.0%         |            0     |
| Q2       | 1342 | 0.0%             | 8.8%                    | 16.1%                   | 99.1%         |            0     |
| Q3       | 1341 | 0.0%             | 18.6%                   | 20.1%                   | 75.5%         |            0.034 |
| Q4       | 1342 | -2.4%            | 35.9%                   | 43.4%                   | 54.2%         |          378.548 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
