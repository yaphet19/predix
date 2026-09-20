"""Hand-computed triple-barrier cases. These exist because the window arithmetic is easy to get subtly wrong:
an off-by-one here shifts every label by one bar and the only symptom is a model that looks slightly too good.
"""
import numpy as np

from predix.models.memecoin_walkforward import label_series


def r0(prices, horizon=3, up=50, down=30, cost=0.0):
    return float(label_series(np.array(prices, float), horizon, up, down, cost)[0])


def test_up_barrier_first():
    # enter at 1.0, next sample +60% clears the +50% barrier before anything falls
    assert round(r0([1.0, 1.0, 1.6, 0.5, 1.0]), 3) == 0.50


def test_stop_first_even_though_a_bigger_rise_follows():
    # -40% hits the stop one sample before the +80%; the rise must not be credited
    assert round(r0([1.0, 1.0, 0.6, 1.8, 1.0]), 3) == -0.30


def test_neither_barrier_marks_to_the_last_sample_in_the_window():
    assert round(r0([1.0, 1.0, 1.05, 1.02, 1.10]), 3) == 0.10


def test_entry_is_the_next_sample_not_the_current_one():
    # The 3x spike sits AT the labelled row, so a trade opened on the next sample never sees it.
    assert round(r0([3.0, 1.0, 1.02, 1.01, 1.03]), 3) == 0.03


def test_same_sample_tie_resolves_to_the_stop():
    # one sample clears both barriers: pessimistic, matching the simulator
    assert round(r0([1.0, 1.0, 0.6, 0.6, 0.6], horizon=3, up=1, down=30), 3) == -0.30


def test_costs_are_charged_both_ways():
    assert round(r0([1.0, 1.0, 1.6, 1.6, 1.6], cost=0.25), 4) == round(0.50 - 0.005, 4)


def test_too_short_to_label_returns_nan():
    assert np.isnan(label_series(np.array([1.0, 1.1]), 3, 50, 30, 0.0)).all()


def test_a_label_never_depends_on_data_past_its_own_window():
    """Truncation invariance: the same rule as tests/test_leakage.py, applied to the label instead of the feature.

    A label for row i watches price[i+2 .. i+1+horizon] and must be settled by the last of those samples. So if
    the series is cut off right after that sample, row i's label has to come out identical. If it moves, some
    later price is leaking into an earlier outcome — which would make every backtest on it meaningless, and would
    not be visible in any accuracy number.
    """
    rng = np.random.default_rng(7)
    # Deliberately volatile, so barriers are hit at many different offsets rather than never.
    price = 100 * np.cumprod(1 + rng.normal(0, 0.05, 300))
    horizon = 12
    full = label_series(price, horizon, 50, 30, 0.25)

    for k in (40, 77, 150, 299, 300):
        part = label_series(price[:k], horizon, 50, 30, 0.25)
        settled = k - horizon - 1          # rows whose whole window fits inside the truncated series
        assert settled > 0
        np.testing.assert_allclose(part[:settled], full[:settled], rtol=0, atol=1e-12)
        # And nothing beyond that is claimed to be known.
        assert np.isnan(part[settled:]).all()


def test_truncation_invariance_holds_when_a_token_collapses_to_dust():
    """The case the survivorship fix exists for: a token that rugs mid-series.

    Its price falls through the stop and stays there. Labels before the collapse must not see it, and labels
    during it must be settled at the sample that crossed the barrier, not at the end of the series.
    """
    price = np.concatenate([np.full(30, 1.0), np.full(30, 0.001)])
    horizon = 6
    full = label_series(price, horizon, 50, 30, 0.0)
    settled = 40 - horizon - 1
    np.testing.assert_allclose(label_series(price[:40], horizon, 50, 30, 0.0)[:settled], full[:settled],
                               rtol=0, atol=1e-12)
    # A row well before the collapse sees a flat price and neither barrier; one at the collapse takes the stop.
    assert round(float(full[0]), 6) == 0.0
    assert round(float(full[27]), 6) == -0.30
