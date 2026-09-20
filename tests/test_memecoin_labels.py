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
