# Research & Modeling Design (decisions a later session must not silently change)

## 1. Universe construction (survivorship control)

- **Memecoins:** a token enters the universe the first time it appears in any discovery feed
  (DexScreener profiles/boosts, GeckoTerminal new/trending pools, Jupiter recent, Raydium new
  pools). Record `first_seen_at`. It never leaves. Dead/rugged tokens stay with their full
  price path (price → 0 is a legitimate label outcome).
- **Majors:** top-50 by market cap **as of each rebalance date** (monthly snapshot from
  CoinGecko), stored as `universe_majors(snapshot_date, symbol, rank)`. Backtests use the
  snapshot valid at time t, never today's list.

## 2. Labels: triple-barrier

For each (token, t): look forward up to horizon H. Label = +1 if price hits +X% (after cost)
before −Y%; −1 if −Y% first; 0 if neither within H. Also store realized return at barrier/expiry.

| Module | H | +X | −Y | Rationale |
|---|---|---|---|---|
| Memecoin | 24h (also 6h, 72h variants) | +50% | −30% | Memecoin moves are large; asymmetry reflects that a 30% stop is already loose. |
| Majors | 7d (also 3d, 14d) | +8% | −5% | Days-to-weeks swing sizes; ~1.6:1 reward:risk. |

Label computation uses the **next available bar after t** as entry, never bar t's close
(prevents "trade on the close you just observed" leakage). Memecoin entry price is marked up by
the slippage model in §5.

## 3. Feature families (all computed with `as_of=t`, from rows `collected_at <= t`)

- Price/volume momentum: returns over 1h/4h/24h/7d, volume z-score, buy/sell txn ratio (DEX),
  volatility, distance from ATH since first_seen.
- Liquidity: pool liquidity USD, liquidity/marketcap, liquidity change 1h/24h, liquidity
  removed events (negative), LP locked/burned (safety).
- Holders (Solana via Helius/RPC, EVM via Etherscan): holder count and its 1h/24h change,
  top-10 concentration, deployer holding %, sniper/bundle share at launch (RugCheck), number of
  wallets that bought in first 5 minutes.
- Safety: GoPlus/RugCheck/Honeypot flags → hard gate + numeric risk score as a feature.
- Social (later): mention velocity (Telegram/Reddit), unique-author ratio, duplicate-text ratio,
  new-account share. **Duplicate-text ratio and new-account share are risk (negative) features.**
- Regime: BTC 7d/30d return, Fear & Greed, SOL/ETH 24h return, total DEX volume 24h change,
  funding-rate extremes (for majors: crowded longs = caution).
- Derivatives (majors): funding rate, OI change, long/short ratio, OI/marketcap.

## 4. Leakage rules (enforced by tests)

1. `FeatureBuilder.build(as_of=t)` must return byte-identical output when rows with
   `collected_at > t` are added to the DB. (`tests/test_leakage.py`)
2. Labels never enter the feature table; label columns are built in a separate module joined
   only at training time.
3. Walk-forward splits with an **embargo** of H after each train window (purged CV).
4. Any feature using "current" metadata (e.g. today's market-cap rank, today's holder count)
   must come from a dated snapshot table, not a live call.
5. Scalers/encoders/calibrators are fit on the train fold only.

## 5. Costs and slippage (be pessimistic)

- Fees: 0.25% DEX swap + priority/gas ≈ $0.50–2 per side (Solana), ~$1–5 (Base), more on ETH
  (memecoin trading on ETH mainnet is largely excluded for small sizes). Majors: 0.1% taker.
- Memecoin slippage model (constant-product approximation): for trade size S and pool
  liquidity L (USD, both sides), price impact ≈ S / (L/2 + S). Add 1% "MEV/latency" penalty.
  Round-trip cost = 2×(fee + impact) + penalty. Trades where round-trip cost > 8% are rejected.
- Report all metrics **after** these costs; also show gross for transparency.

## 6. Modeling ladder

1. Rules baseline: e.g. memecoin = passes safety AND liquidity ≥ $25k AND holder growth 1h > 0
   AND top-10 concentration < 40% AND age < 48h. Majors = 7d momentum > 0 AND funding not extreme.
2. Momentum-only logistic regression.
3. LightGBM (max_depth ≤ 6, strong regularization, monotone constraints on safety score).
4. Only then: sequence model, only if it beats (3) walk-forward after costs.

## 7. Evaluation (walk-forward only)

Report per module, per fold and pooled: precision@k (k = number of signals we would actually
send), hit rate, avg win / avg loss, profit factor, max drawdown, Sharpe (daily), after-cost
P&L vs. buy-and-hold BTC and vs. equal-weight top-10, Brier score and reliability curve.
**If pooled after-cost P&L does not beat hold-BTC with a plausible margin, say so and do not ship
that module's BUY-CANDIDATE signals** (WATCH/AVOID from the safety layer still ship).

## 7b. Confidence definition (refinement, 2026-09-16)

The raw "+X% before −Y%" event has a ~20–35% base rate on majors, so a 58% threshold on it would never fire.
**Confidence shown to the user = calibrated P(the trade is profitable after costs under the exit rules)**, i.e.
P(triple-barrier realized return > 0). The triple-barrier hit/stop rates are still reported for the selected signals.
AVOID for majors is relative: confidence below (base rate − 8 pts); WATCH when it is near the base rate ("no edge").

## 8. Calibration

Isotonic regression fit on validation folds' out-of-sample probabilities; dashboard shows
reliability plot with bin counts. Confidence displayed = calibrated probability of the +1 label.

## 9. Exploratory research questions to answer first (Phase 4 report)

- What fraction of newly discovered tokens are dead (liquidity < $1k) within 24h / 7d?
- Of those that "pumped" (+100% within 24h), what did liquidity, holder growth, top-10
  concentration and buy/sell ratio look like in the hour before?
- Does DexScreener "boosted" status predict pumps or dumps?
- How much of the pump-then-dump is captured by the −30% barrier (i.e., realistic exits)?
- Majors: does funding-rate extremity predict 7d reversal? Does OI growth with flat price
  precede liquidation cascades?
