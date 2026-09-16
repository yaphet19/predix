import numpy as np
import pandas as pd

from predix.labels import triple_barrier


def _bars(closes):
    c = np.array(closes, float)
    return pd.DataFrame({"open": c, "high": c * 1.001, "low": c * 0.999, "close": c})


def test_up_barrier_hit_uses_next_open_as_entry():
    df = _bars([100, 100, 105, 112, 100, 100, 100, 100])
    out = triple_barrier(df, horizon=5, up_pct=8, down_pct=5)
    assert out.loc[0, "label"] == 1 and out.loc[0, "bars"] == 3  # entry 100 @bar1, +8% hit at bar3 (high 112.1)


def test_down_barrier_and_pessimistic_same_bar():
    df = _bars([100, 100, 94, 100, 100, 100, 100])
    out = triple_barrier(df, horizon=5, up_pct=8, down_pct=5)
    assert out.loc[0, "label"] == -1
    df2 = pd.DataFrame({"open": [100, 100, 100], "high": [100, 100, 120], "low": [100, 100, 90], "close": [100, 100, 100]})
    assert triple_barrier(df2, 2, 8, 5).loc[0, "label"] == -1


def test_expiry_label_zero_and_costs_applied():
    df = _bars([100, 100, 101, 102, 101, 100, 100, 100, 100])
    out = triple_barrier(df, horizon=4, up_pct=8, down_pct=5, cost_pct=0.1)
    assert out.loc[0, "label"] == 0 and abs(out.loc[0, "ret"] - (101 / 100 - 1 - 0.002)) < 1e-9


def test_insufficient_future_rows_are_unlabeled_not_guessed():
    df = _bars([100] * 6)
    out = triple_barrier(df, horizon=5, up_pct=8, down_pct=5)
    assert out["label"].isna().sum() >= 5


def test_no_lookahead_appending_future_bars_does_not_change_past_labels():
    base = _bars(list(np.linspace(100, 110, 30)))
    a = triple_barrier(base, 5, 8, 5)
    more = pd.concat([base, _bars([300] * 10)], ignore_index=True)
    b = triple_barrier(more, 5, 8, 5)
    idx = a["label"].notna()
    pd.testing.assert_frame_equal(a[idx], b.loc[idx.index[idx]])
