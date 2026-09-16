from __future__ import annotations

import streamlit as st

from predix.dashboard.ui import page_setup

SECTIONS = {
    "Start here: what this system is and is not": """
Predix is an **advisory research tool**. It reads public data, checks tokens for known scam patterns, and, once its models have a measured track record, tells you which assets look worth a closer look. It **never** holds your keys, connects to a wallet, or places a trade.

It runs in **paper-trading mode** first: every recommendation is tracked as if you had acted on it, with realistic fees and slippage, and compared to the simplest possible alternative, just holding Bitcoin. If it cannot beat that over 4–6 weeks, the honest conclusion is that you should not use it with real money, and the dashboard will say so.

Two rules that override everything:
1. A token that fails a safety check is **AVOID**, no matter how exciting the chart or the chatter.
2. Confidence numbers are calibrated against history. They are not opinions and never promises.
""",
    "Market cap, FDV and why memecoin numbers mislead": """
**Market cap** = price × circulating tokens. **FDV** (fully diluted value) = price × *all* tokens that will ever exist. For a memecoin, a "$5M market cap" can be created out of thin air: someone puts $20k of liquidity into a pool, sets a huge supply, and the arithmetic produces millions. The number you should look at instead is **liquidity**, because that is the real money you could actually get out.
""",
    "Liquidity and slippage": """
A DEX (decentralized exchange) trade does not match you with another person; it trades against a **pool** of two tokens. **Liquidity** is how much money is in that pool.

**Slippage** is how much your own trade moves the price. Rough rule (constant-product pools): buying with an amount equal to 1% of the pool's size moves the price about 2%; 10% of the pool moves it about 20%. Selling is the same in reverse. This is why the system caps any position at 2% of pool liquidity and rejects trades whose round-trip cost exceeds 8%: on a $20k pool, a $2k buy plus the later sell can cost you 20% before the price moves at all.

Small pools also mean **you may not be able to exit**. If liquidity is pulled, the pool is empty and the token's price is meaningless.
""",
    "Rug pulls, honeypots and the other ways a memecoin goes to zero": """
- **Rug pull**: the creator removes the liquidity from the pool. Price collapses instantly to nothing. Defense: check whether liquidity is **locked** (in a time-lock contract) or **burned** (sent to an address nobody controls).
- **Honeypot**: the contract lets you buy but silently blocks selling. Defense: a simulated buy-and-sell (Honeypot.is, GoPlus) before you ever touch it.
- **Mint authority** (Solana) / **mintable** (EVM): the creator can create unlimited new tokens and dump them on you. Defense: mint authority must be revoked.
- **Freeze authority** (Solana): the creator can freeze the tokens in your wallet. Must be revoked.
- **Hidden taxes**: a contract can charge 30%, 50% or 99% on sells. The system fails anything above 10%.
- **Concentration**: if ten wallets hold 60% of the supply, they decide the price, not the market. Insider wallets and "bundled" launch buys (many wallets buying in the same block as the launch) are a red flag.
- **Upgradeable contracts**: a proxy contract with a live owner can change all of the above *after* you buy.
- **Slow rug**: no single dramatic event; the team and early wallets simply sell into every bounce until nothing is left. The holder-flow features are designed to catch this.

The Safety page checks all of these automatically and tells you which ones it *could not* verify, which is itself a risk.
""",
    "Social hype: why more mentions is not a buy signal": """
Attention can be bought. Paid promotion (DexScreener "boosts"), Telegram raid groups, and bot networks all produce mention spikes on demand, and the people behind them are usually selling into the attention they created. Predix therefore treats **coordinated** activity as a risk signal: many new or low-follower accounts, identical phrasing, a burst with no organic spread. Genuine, diverse, growing interest is measured separately, and even then it is only one input among on-chain facts that cannot be faked.
""",
    "Momentum, funding rates and market regime (for BTC, ETH, SOL and the top 50)": """
- **Momentum**: assets that have gone up over the past weeks have, historically, been slightly more likely to keep going for a while, and vice versa. It is a weak but real effect; it is the baseline every fancier model has to beat.
- **Funding rate**: on perpetual futures, longs pay shorts (or the reverse) every 8 hours to keep the contract near spot. Very high positive funding means the crowd is leveraged long. That is when sharp drops (liquidation cascades) happen. Predix uses extreme funding as a caution signal, not a buy signal.
- **Open interest**: total size of open futures positions. Rising OI with a flat price means leverage is building; whichever way it breaks, it moves fast.
- **Regime**: when BTC is trending down, almost everything else falls harder and new memecoins die faster. The system requires more evidence in RISK-OFF and sizes down.
- **Fear & Greed**: a composite sentiment index. Extreme greed has more often preceded pullbacks; extreme fear has more often been a better accumulation zone for majors. It is a mild input.
""",
    "How to read a signal": """
| Field | Meaning |
|---|---|
| **Action** | BUY-CANDIDATE (worth your own look, sized small), WATCH (interesting, insufficient evidence), AVOID (failed safety or expected to fall) |
| **Confidence** | Calibrated probability the profit target is hit before the stop. 65% means roughly 13 of 20 similar past signals worked. |
| **Max position** | Ceiling as % of your total crypto money. Memecoins: 1% each, 5% in total. Majors: up to 10% each. |
| **Invalid if** | The exit rule. When it triggers, the idea is wrong and the position is closed in paper trading. |
| **Why this could go to zero** | Memecoin-only. The plainest statement of the downside, generated from the actual risk facts. |
""",
    "How the system avoids fooling itself (and you)": """
- **No lookahead**: every feature is computed only from data that existed at that moment. A test appends future data and asserts nothing changes.
- **No survivorship bias**: the training set includes every token the system discovered, including the ones that rugged or went to zero. Models trained only on winners learn nonsense.
- **Walk-forward validation**: the model is trained on the past and tested on the following weeks, repeatedly, never on data it has seen.
- **Costs charged**: fees, gas and a liquidity-based slippage model are deducted from every hypothetical trade.
- **Calibration checked**: the Model Performance page plots stated confidence against actual outcomes.
- **Baseline comparison**: everything is shown next to "just hold BTC". If the system cannot beat that, it says so.
""",
    "Position sizing for a beginner": """
Assume any single memecoin can go to zero, because many do. The defaults are: no more than **1%** of your crypto money in one memecoin, **5%** in all memecoins together, at least **15%** in cash or stablecoins, and larger (but still capped) positions only in BTC, ETH and SOL. These are ceilings, not targets. Sizing down is always allowed; sizing up because a signal "feels strong" is exactly the mistake the rules exist to prevent.
""",
    "Glossary": """
**DEX** decentralized exchange (Raydium, Uniswap, Jupiter routes across them). **Pool / pair** the token pair you trade against. **LP** liquidity provider tokens; whoever holds them can withdraw the pool. **Mint** (Solana) the token's address. **Contract** (EVM) the token's address. **Base / Solana / Ethereum** the blockchains covered. **Perp** perpetual futures contract. **OI** open interest. **ATR** average true range, a volatility measure used to set stops. **Triple-barrier label** the way the model is trained: did price hit +X% before −Y% within a time window? **Walk-forward** train on the past, test on the next slice, repeat. **Calibration** whether stated probabilities match observed frequencies.
""",
}


def render() -> None:
    page_setup("Beginner's Guide", "Plain-language explanations of everything the dashboard shows. Read the first two sections before anything else.")
    for i, (title, body) in enumerate(SECTIONS.items()):
        with st.expander(title, expanded=(i == 0)):
            st.markdown(body)
