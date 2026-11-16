"""How much of the paper book's liquidity_drop losses is the collapse, and how much is catching it late?

The book's losses are dominated by liquidity_drop exits. That single label covers two very different failures
with very different remedies:

  * the collapse itself - the pool emptied and there was never a good price to leave at, in which case the entry
    rule is the problem and no amount of faster reacting helps;
  * exit LATENCY - a fine price existed between the previous snapshot and the one that triggered the exit, and
    the book simply was not looking. That is a sampling problem, and it is fixable.

This separates them by replaying each exit against the token's own dense price path. It reports what was
available and what was taken, and nothing else: the exit threshold is NOT tuned on this output. Picking a
threshold because it would have improved these particular trades is fitting to the book's own history, which is
the same error as tuning a model on its test set.
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from predix.core import db

t = db.query("""
    SELECT p.trade_id, p.symbol, p.chain, s.address, p.entry_time, p.entry_price,
           p.exit_time, p.exit_price, p.pnl_usd, p.qty, p.exit_reason
    FROM paper_trades p LEFT JOIN signals s USING (signal_id)
    WHERE p.exit_reason = 'liquidity_drop' AND s.address IS NOT NULL
    ORDER BY p.exit_time""")
if t.empty:
    raise SystemExit("no liquidity_drop exits with a resolvable address")

rows = []
for _, r in t.iterrows():
    px = db.query("""SELECT collected_at, price_usd, liquidity_usd FROM token_snapshots
                     WHERE chain = ? AND address = ? AND collected_at BETWEEN ? AND ?
                     ORDER BY collected_at""",
                  [r.chain, r.address, r.entry_time, r.exit_time])
    if len(px) < 3:
        continue
    held = px[px.collected_at > r.entry_time]
    if held.empty:
        continue
    # The gap the book actually had to act in: between the last snapshot before the exit and the exit itself.
    prior = held.iloc[-2] if len(held) > 1 else held.iloc[0]
    best = held.price_usd.max()                      # best price available at ANY point while holding
    rows.append(dict(
        symbol=r.symbol, pnl=r.pnl_usd, snaps=len(held),
        hold_h=(r.exit_time - r.entry_time).total_seconds() / 3600,
        gap_min=(r.exit_time - prior.collected_at).total_seconds() / 60,
        exit_px=r.exit_price, prior_px=prior.price_usd, best_px=best, entry_px=r.entry_price,
        drop_last_leg=prior.price_usd and r.exit_price / prior.price_usd - 1,
        vs_best=r.exit_price / best - 1 if best else np.nan,
        liq_last=prior.liquidity_usd))

d = pd.DataFrame(rows)
print(f"{len(d)} liquidity_drop exits with a replayable price path "
      f"(of {len(t)} total), net ${d.pnl.sum():,.1f}\n")
print(d[["symbol", "pnl", "snaps", "hold_h", "gap_min", "drop_last_leg", "vs_best"]]
      .to_string(index=False, float_format=lambda v: f"{v:,.3f}"))

print(f"\nsampling gap before the exit:  median {d.gap_min.median():.1f} min, "
      f"max {d.gap_min.max():.1f} min  (nominal cadence is 5 min)")
print(f"price move over that last leg: median {d.drop_last_leg.median():+.1%}, "
      f"worst {d.drop_last_leg.min():+.1%}")
print(f"exit price vs the best price seen while holding: median {d.vs_best.median():+.1%}")

# The decisive split. If the exit was near the best price ever available, the collapse was the whole story.
late = d[d.vs_best < -0.5]
print(f"\nexits taken more than 50% below the best price available while holding: {len(late)} of {len(d)}")
print(f"  their combined P&L ${late.pnl.sum():,.1f} of ${d.pnl.sum():,.1f}")
print(f"  of those, how many had a sampling gap wider than 10 min: {(late.gap_min > 10).sum()}")
print("\nRead with care: 'best price while holding' is hindsight - no rule could reliably sell at the top. It is\n"
      "an upper bound on what better timing could have saved, not a forgone profit.")
