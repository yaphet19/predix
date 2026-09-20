"""Is a missed snapshot independent of what the price is doing, or does it cluster on collapses?

If the feed stops returning a pair *because* it is dying, then the gaps are not random missing data - they are
missing exactly where the outcome is worst. That would bias every label and every backtest built on this data,
and it would look like nothing at all in an average cadence number.
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from predix.core import db

q = db.query("""
    SELECT s.chain, s.address, s.collected_at, s.price_usd, s.liquidity_usd
    FROM token_snapshots s JOIN tokens t USING (chain, address)
    WHERE s.collected_at > now() - INTERVAL 12 HOUR AND t.first_seen_at > now() - INTERVAL 72 HOUR
      AND s.price_usd > 0
    ORDER BY s.chain, s.address, s.collected_at""")
g = q.groupby(["chain", "address"])
q["gap_min"] = g.collected_at.diff().dt.total_seconds() / 60
q["ret"] = g.price_usd.pct_change()
q["liq_chg"] = g.liquidity_usd.pct_change()
d = q.dropna(subset=["gap_min", "ret"])
d = d[d.gap_min <= 60]

normal = d[d.gap_min <= 6]
missed = d[d.gap_min > 6]
print(f"gaps at or under 6 min: {len(normal):,}   gaps over 6 min (a missed pass): {len(missed):,} "
      f"({len(missed) / len(d):.1%})\n")
print(f"{'':<22} {'median ret':>11} {'mean ret':>10} {'share < -20%':>13} {'median liq chg':>15}")
for name, x in (("after a normal gap", normal), ("after a missed pass", missed)):
    print(f"  {name:<20} {x.ret.median():>+10.2%} {x.ret.mean():>+10.2%} "
          f"{(x.ret < -0.2).mean():>12.1%} {x.liq_chg.median():>+15.2%}")
