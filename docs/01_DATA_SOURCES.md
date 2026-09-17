# Data Sources: ranked by signal value, with live reachability (probed 2026-09-16 from the build container)

Build connectors in this order. "Reach" = HTTP status from this container; 451/403 usually
means geo-block or requires auth, not that the source is dead. Verify from the user's machine.

## Tier 1 — build first (free, no key, highest signal)

| # | Source | Use | Reach | Notes |
|---|---|---|---|---|
| 1 | **DexScreener** (`api.dexscreener.com`) | Memecoin discovery (token-profiles, token-boosts), pairs, live price/liquidity/vol/txns | 200 | Live only, no history → this is why we must collect continuously. ~300 req/min. Boosted tokens = paid promotion = mild negative/risk feature. |
| 2 | **GeckoTerminal** (`api.geckoterminal.com/api/v2`) | New pools, trending pools, **OHLCV history per pool** (minute/hour/day) | 200 | 30 req/min free. Our only free memecoin *history* source → backbone of the memecoin training set. |
| 3 | **GoPlus Security** | Token safety EVM (Base/ETH) + Solana (`/solana/token_security`) | 200 | Free tier. Honeypot, taxes, mintable, owner, holder concentration, LP lock. |
| 4 | **RugCheck** (`api.rugcheck.xyz/v1/tokens/{mint}/report`) | Solana mint/freeze authority, LP lock, top holders, insider/bundle flags, risk score | 200 | Free. |
| 5 | **Honeypot.is** (`api.honeypot.is/v2/IsHoneypot`) | EVM honeypot simulation (Base/ETH) | 200 | Free. |
| 6 | **Binance Vision** (`data.binance.vision`, static zips) | Historical klines, **futures metrics: open interest, long/short ratio, funding** for majors | 200 | Static files, not the API (API is 451 geo-blocked here). Best free history for the majors module. |
| 7 | **Coinbase Exchange** / **Kraken** public candles | Majors OHLCV (live + history), US-accessible | 200/200 | Use as live price source for majors and cross-check. |
| 8 | **OKX**, **Bitget**, **Gate.io** public funding/OI | Live derivatives for majors | 200 | Bybit 403, Binance API 451 from here; these three work unauthenticated. |
| 9 | **Coinglass public v2** (`open-api.coinglass.com/public/v2/funding`) | Aggregated funding across exchanges | 200 | Unauth endpoint works; verify rate limits. |
| 10 | **Fear & Greed** (`api.alternative.me/fng/`) | Regime feature | 200 | Free, has history. |
| 11 | **DefiLlama** (`api.llama.fi`) | TVL per chain/protocol, stablecoin supply | 200 | Free. |
| 12 | **CoinGecko** free | Top-50 universe, market caps, categories, coin metadata | 200 | ~30 req/min no key; Demo key raises limits (free). |
| 13 | **CoinMarketCap data-api** (`api.coinmarketcap.com/data-api/v3`) | Alternate listings | 200 | Unofficial web endpoint — prefer CoinGecko; pro-api needs free key. |
| 14 | **Solana public RPC** (`api.mainnet-beta.solana.com`) | `getTokenLargestAccounts`, supply, mint/freeze authority, tx counts | 200 | Rate-limited; use Helius (free key) for anything heavy. |
| 15 | **Etherscan v2** (`api.etherscan.io/v2/api?chainid=…`) | Base + ETH holders, deployer wallet history, contract verified? | 200 | Free key works for ETH (chainid 1) only; **Base (8453) now requires a paid Etherscan plan** (verified 2026-09-16). Use Basescan-free alternatives: GoPlus holder data + Helius-style RPC via Alchemy free tier for Base. |
| 16 | **Jupiter lite-api** (`lite-api.jup.ag/tokens/v2/recent`, `/price/v3`) | Recent Solana tokens, prices, "organic score" | 200 | Free, no key. |
| 17 | **Raydium v3** (`api-v3.raydium.io/pools/info/list`) | New Raydium pools (post-pump.fun graduation) | 200 | Free. |
| 18 | **RSS**: CoinDesk (feedburner), Decrypt, The Block, Cointelegraph | News flow, keyword hits per asset | 200 | Free. |

## Tier 2 — needs a free key or signup (ask the user)

| Source | Value | Cost | Worth it? |
|---|---|---|---|
| **Helius** (Solana RPC + DAS + webhooks) | Holder snapshots (in use: 4 credits/token, ~0.7M/month at 60 tokens per 15 min), deployer wallet history, smart-money tracking | Free tier 1M credits/mo | **In use.** Core for Solana on-chain features. |
| **Etherscan** (covers Base) | As above | Free | **Yes.** |
| **CoinGecko Demo key** | Higher limits, historical market data | Free | Yes. |
| **Telegram API id/hash** (Telethon, public channels only) | Channel mention velocity | Free | Yes, but read-only on public channels; no fake accounts. |
| **Reddit OAuth app** (type "script") | r/CryptoCurrency, r/SolanaMemeCoins… (403 without auth) | Free | Yes. **Policy constraints (Reddit Data API / Responsible Builder):** read-only, non-commercial, ≤100 req/min, user-agent `platform:app-id:version (by /u/name)`, no ML training on Reddit text, store only derived aggregates (counts, unique authors, duplicate-text ratio), do not retain raw post text; commercial use later would require Reddit approval. |
| **YouTube Data API key** | Video mention counts | Free (10k units/day) | Marginal; do later. |
| **CryptoPanic** | News + votes (403 without token) | Free tier | Marginal; RSS covers most of it. |
| **Dune** | Custom on-chain SQL | Free tier limited | Later; Helius+Etherscan cover Phase 1–6. |
| **X/Twitter API** | Mentions, velocity, account age (bot detection) | **$100–200/mo Basic** | **Not yet.** Expensive and rate-limited; only pay after research shows social velocity adds value beyond on-chain + DEX features. Telegram/Reddit proxy first. |
| **Birdeye** | Solana token lists, trades, wallet PnL (401 without key) | Free tier small; Starter ~$99/mo | **Not yet.** Revisit if Helius is insufficient for wallet flows. |
| **LunarCrush / Santiment** | Social aggregates (401/400 without key) | $30–$150+/mo | **Not yet.** Aggregators lag; evaluate only after our own social pipeline is measured. |
| **Token Sniffer** | EVM contract scoring (401 without key) | Paid | No; GoPlus + Honeypot.is cover it. |
| **pump.fun** | Launch feed (frontend API 530/404 — endpoints unstable/blocked) | Free but unofficial | Do **not** scrape. Use Jupiter recent tokens + Raydium new pools + GeckoTerminal new pools as the launch feed; use pump.fun only via a documented/official endpoint if one is available. |
| **Google Trends** (pytrends) | Retail interest | Free, unofficial, fragile (400 here) | Low priority. |
| **ETF flows** (Farside 403) | Macro | Free but blocked | Use RSS/news keyword proxy or skip; low priority for a beginner system. |

## Cost table summary

| Item | Monthly | Recommendation |
|---|---|---|
| Everything in Tier 1 + free keys | $0 | Start here. |
| X/Twitter Basic | ~$100–200 | Only if research proves social lift. |
| Birdeye Starter | ~$99 | Only if Helius wallet-flow features prove insufficient. |
| LunarCrush/Santiment | $30–150 | Not recommended. |
| Helius paid | $49+ | Only if free credits run out (unlikely at our polling rates). |

## Signal-value reasoning (plain language)

On-chain and liquidity facts (who holds the token, whether liquidity is locked, whether the
deployer can mint more) are *hard* signals and are cheap. Social mentions are *soft*, easy to
fake, and expensive to collect. So the pipeline is built on-chain-first, and social velocity is
treated as a risk modifier (coordinated bursts from new/low-follower accounts → negative).

## Hosting (free)

| Piece | Where | Cost | Limit that matters |
|---|---|---|---|
| Collector + paper trading | GitHub Actions, `*/15` schedule, public repo | $0 | Unlimited minutes for public repos (2,000/mo private); schedules pause after 60 days without a commit |
| State | Orphan `data` branch, force-pushed each run (~30 MB) | $0 | Repo size stays flat |
| Dashboard | Streamlit Community Cloud | $0 | 1 GB RAM; sleeps after inactivity, wakes on visit |
