import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from predix.core import db

# Actual inter-snapshot intervals over the last 12h, split by token age (the 72h boundary decides which job
# is supposed to cover a token: snapshot_young every 5 min, snapshot_old every 60).
q = db.query("""
    SELECT s.chain, s.address, s.collected_at, t.first_seen_at
    FROM token_snapshots s JOIN tokens t USING (chain, address)
    WHERE s.collected_at > now() - INTERVAL 12 HOUR
    ORDER BY s.chain, s.address, s.collected_at""")
q["age_h"] = (q.collected_at - q.first_seen_at).dt.total_seconds() / 3600
q["gap_min"] = q.groupby(["chain", "address"]).collected_at.diff().dt.total_seconds() / 60
g = q.dropna(subset=["gap_min"])
young, old = g[g.age_h <= 72], g[g.age_h > 72]
for name, d, target in (("young (<=72h, target 5 min)", young, 5), ("old (>72h, target 60 min)", old, 60)):
    if d.empty:
        print(f"{name}: no rows"); continue
    p = np.percentile(d.gap_min, [10, 25, 50, 75, 90])
    print(f"{name}: {len(d):,} gaps over {d.address.nunique():,} tokens")
    print("   p10 %.1f  p25 %.1f  median %.1f  p75 %.1f  p90 %.1f min   (target %d)" % (*p, target))

# How long does one snapshot_young pass actually take, and how many tokens must it cover?
print("\ntokens the young job must cover each pass:",
      db.query("SELECT count(*) n FROM tokens WHERE first_seen_at > now() - INTERVAL 72 HOUR").n.iloc[0])
jr = db.query("SELECT job, last_run FROM job_runs ORDER BY job")
print("\njob_runs (the tick-mode cadence guard):")
print(jr.to_string(index=False))
