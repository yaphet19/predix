# Exploratory research: newly discovered memecoins

_Generated 2026-09-19 00:33 UTC from 11420 tokens discovered since 2026-09-16 21:52 UTC across base, ethereum, solana. Includes every token discovered, dead or alive (no survivorship filter)._

Outcomes are measured from the first snapshot the system took of each token. This dataset grows every day the collector runs; numbers below are early and will move. Nothing here is a trading rule yet.

## 1. What happens to a newly discovered token?

| horizon   |     n | median return   | mean return   | share up   | share +50% at some point   | share +100% at some point   | share -50% at some point   | dead   |
|:----------|------:|:----------------|:--------------|:-----------|:---------------------------|:----------------------------|:---------------------------|:-------|
| 1h        | 10968 | 0.0%            | 340966.5%     | 16.9%      | 11.1%                      | 6.2%                        | 16.8%                      | 81.0%  |
| 6h        |  8807 | 0.0%            | 72080775.7%   | 18.0%      | 13.1%                      | 7.5%                        | 19.7%                      | 81.3%  |
| 24h       |  5781 | 0.0%            | 9173958652.6% | 23.6%      | 18.6%                      | 12.5%                       | 23.7%                      | 82.6%  |

By chain (longest horizon available):

| chain    |    n | median ret 24h   | share +50%   | share -50%   | dead   |
|:---------|-----:|:-----------------|:-------------|:-------------|:-------|
| base     | 1252 | 0.0%             | 33.5%        | 27.6%        | 43.5%  |
| ethereum |  244 | 0.0%             | 23.4%        | 35.7%        | 75.8%  |
| solana   | 4285 | 0.0%             | 13.9%        | 21.9%        | 94.4%  |

## 2. Did the safety verdict at discovery predict the outcome (24h)?

| bucket    |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg verdict |
|:----------|-----:|:-----------------|:------------------------|:------------------------|:--------------|--------------:|
| FAIL      | 3973 | 0.0%             | 9.9%                    | 20.7%                   | 93.9%         |             0 |
| PASS      |  176 | -2.1%            | 48.3%                   | 45.5%                   | 63.1%         |             0 |
| WARN      | 1627 | 0.0%             | 36.6%                   | 28.9%                   | 57.3%         |             0 |
| unchecked |    5 | 0.0%             | 0.0%                    | 0.0%                    | 0.0%          |             0 |

## 3. Paid promotion (DexScreener boost) at discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg boosted0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|---------------:|
| False    | 5704 | 0.0%             | 18.1%                   | 23.5%                   | 83.3%         |              0 |
| True     |   77 | -15.2%           | 50.6%                   | 37.7%                   | 29.9%         |              1 |

## 4. Liquidity at discovery, quartiles (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------:|
| Q1       | 1446 | 0.0%             | 11.1%                   | 16.2%                   | 98.1%         |      0     |
| Q2       | 1445 | 0.0%             | 9.6%                    | 16.5%                   | 99.2%         |      0     |
| Q3       | 1445 | 0.0%             | 14.1%                   | 24.2%                   | 85.1%         |    718.729 |
| Q4       | 1445 | 0.0%             | 39.4%                   | 38.1%                   | 47.9%         | 246389     |

## 5. Buy/sell pressure in the hour before discovery (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg bs_ratio0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|----------------:|
| Q1       | 1446 | 0.0%             | 4.6%                    | 11.7%                   | 86.9%         |           0.786 |
| Q2       | 1445 | -0.9%            | 13.7%                   | 30.9%                   | 86.8%         |           1.227 |
| Q3       | 1445 | 0.0%             | 23.5%                   | 15.4%                   | 80.0%         |           1.899 |
| Q4       | 1445 | -3.5%            | 32.5%                   | 36.9%                   | 76.6%         |           6.456 |

## 6. Token age at discovery, quartiles in hours (24h)

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg age_h0 |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-------------:|
| Q1       | 1437 | -0.2%            | 14.3%                   | 21.6%                   | 95.7%         |        0.02  |
| Q2       | 1437 | 0.0%             | 17.5%                   | 18.4%                   | 90.5%         |        0.039 |
| Q3       | 1437 | 0.0%             | 22.3%                   | 28.0%                   | 78.5%         |        0.081 |
| Q4       | 1437 | 0.0%             | 20.5%                   | 27.4%                   | 66.2%         |      767.477 |

## 7. Liquidity / fully-diluted value at discovery (24h)

Low = tiny real money behind a big headline market cap.

| bucket   |    n | median ret 24h   | share +50% within 24h   | share -50% within 24h   | dead by 24h   |   avg liq_to_fdv |
|:---------|-----:|:-----------------|:------------------------|:------------------------|:--------------|-----------------:|
| Q1       | 1400 | 0.0%             | 6.9%                    | 18.1%                   | 98.1%         |            0     |
| Q2       | 1399 | 0.0%             | 8.4%                    | 16.5%                   | 99.1%         |            0     |
| Q3       | 1399 | 0.0%             | 17.9%                   | 19.7%                   | 76.3%         |            0.033 |
| Q4       | 1399 | -3.2%            | 36.2%                   | 43.8%                   | 54.6%         |          363.171 |

## 8. Reading

_Add plain-language interpretation after the first full day of data._
