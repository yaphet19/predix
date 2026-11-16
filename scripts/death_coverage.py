"""How much of a dying token's final hour did we actually observe?

The liquidity-floor bug (fixed this morning) deleted collapses from the labels. The fix put them back — but only
the ones that were *recorded*. If the feed stops returning a pair as it dies, the collapse is missing from the
raw data too, and no labelling change can recover it. This bounds that second, deeper hole.

Method: a token counts as dead if its last snapshot is more than 2 hours old while the collector was running and
the token was young enough to be on the 5-minute tier. In its final hour it should therefore have ~12 snapshots.
Living tokens of the same age are the control: whatever shortfall they show is ordinary missed passes, not death.
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from predix.core import db

q = db.query("""
    WITH last AS (
      SELECT chain, address, max(collected_at) AS t_last, min(collected_at) AS t_first, count(*) AS n
      FROM token_snapshots GROUP BY 1, 2
    )
    SELECT l.*, t.first_seen_at,
           date_diff('minute', l.t_last, (SELECT max(collected_at) FROM token_snapshots)) AS stale_min
    FROM last l JOIN tokens t USING (chain, address)
    WHERE l.n >= 12 AND t.first_seen_at > (SELECT max(collected_at) FROM token_snapshots) - INTERVAL 72 HOUR
      AND date_diff('minute', l.t_first, l.t_last) >= 90""")

    # The >=90 minute span matters. Without it the "living" control is meaningless: a token discovered 20 minutes
    # ago cannot have 12 snapshots in its final hour, so the control would show a shortfall that is just youth.
    # A first pass without this filter reported living tokens at median 7 of 12 and dying tokens at 12 of 12,
    # i.e. dying tokens apparently better observed, which was an artefact of exactly that.
print(f"tokens with at least 12 snapshots and young enough for the 5-minute tier: {len(q):,}")

dead = q[q.stale_min > 120]
alive = q[q.stale_min <= 15]
print(f"  dead (no snapshot for >2h): {len(dead):,}   living (seen in last 15 min): {len(alive):,}\n")

def final_hour(rows: pd.DataFrame, label: str):
    got = []
    for _, r in rows.iterrows():
        n = db.query("""SELECT count(*) c FROM token_snapshots
                        WHERE chain = ? AND address = ? AND collected_at > ? - INTERVAL 60 MINUTE
                          AND collected_at <= ?""",
                     [r.chain, r.address, r.t_last, r.t_last]).c.iloc[0]
        got.append(min(n, 12))
    g = np.array(got)
    print(f"{label}: snapshots in the final observed hour (12 = full coverage)")
    print("   median %.0f   mean %.1f   share with <=6 (half the hour missing) %.0f%%"
          % (np.median(g), g.mean(), 100 * (g <= 6).mean()))
    return g

# Sampling keeps this cheap; the point is the contrast, not a census.
d = final_hour(dead.sample(min(len(dead), 250), random_state=0), "dying tokens  ")
a = final_hour(alive.sample(min(len(alive), 250), random_state=0), "living tokens ")
print(f"\nshortfall attributable to dying rather than ordinary missed passes: "
      f"{np.median(a) - np.median(d):.0f} snapshots of 12 at the median")
print("\nWhat this bounds: the survivorship fix restored collapses that were RECORDED but filtered out. Whatever\n"
      "is missing here was never recorded, so no labelling change reaches it. A large gap would mean the dataset\n"
      "still systematically under-observes exactly the outcomes that matter most.")
