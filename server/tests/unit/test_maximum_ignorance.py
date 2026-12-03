"""Taleb maximum-ignorance probability (arXiv:2612.03869)."""

import math

import pytest

from core.maximum_ignorance import maximum_ignorance_p


def _binom_cdf(m: int, n: int, p: float) -> float:
    """Independent binomial CDF, for checking the root. Small m only."""
    total = 0.0
    q = 1.0 - p
    for k in range(m + 1):
        total += math.comb(n, k) * (p ** k) * (q ** (n - k))
    return total


@pytest.mark.parametrize(
    "n,m,expected",
    [
        (60, 0, 0.011486),
        (1000, 0, 0.000693),
        (1000, 1, 0.001678),
        (1000, 2, 0.002673),
        (1000, 5, 0.005668),
        (1000, 9, 0.009665),
        (30, 0, 0.022840),
        (30, 1, 0.055317),
        (30, 2, 0.088141),
    ],
)
def test_paper_sanity_checks(n, m, expected):
    # Published figures are rounded: percent to 4 decimals, or 6 decimals
    # for the n=60 closed form. Half a unit in the last place is 5e-7.
    assert maximum_ignorance_p(m, n) == pytest.approx(expected, abs=5e-7)


def test_zero_events_matches_closed_form():
    for n in (1, 2, 10, 30, 60, 365, 1000):
        assert maximum_ignorance_p(0, n) == pytest.approx(1.0 - 2.0 ** (-1.0 / n))


def test_every_trial_is_an_event():
    assert maximum_ignorance_p(1, 1) == 1.0
    assert maximum_ignorance_p(30, 30) == 1.0
    assert maximum_ignorance_p(1000, 1000) == 1.0


def test_one_trial_no_event_is_one_half():
    assert maximum_ignorance_p(0, 1) == 0.5


def test_single_gap_in_two_trials_is_sqrt_half():
    # F_p(1) = 1 - p^2 = 1/2 for n=2, so p = sqrt(1/2). Median of Beta(2, 1).
    assert maximum_ignorance_p(1, 2) == pytest.approx(math.sqrt(0.5), abs=1e-12)


@pytest.mark.parametrize(
    "n,m",
    [(30, 1), (30, 2), (1000, 1), (1000, 5), (1000, 9), (10, 3)],
)
def test_observed_count_is_a_median_outcome(n, m):
    p = maximum_ignorance_p(m, n)
    assert _binom_cdf(m, n, p) == pytest.approx(0.5, abs=1e-9)


def test_floor_exceeds_empirical_frequency_until_every_year_triggers():
    n = 40
    for m in range(n):
        empirical = m / n
        assert maximum_ignorance_p(m, n) > empirical
    assert maximum_ignorance_p(n, n) == 1.0


@pytest.mark.parametrize(
    "m,n",
    [(-1, 10), (11, 10), (0, 0), (1, -5), (True, 10), (1, True), (1.5, 10), (1, 10.0)],
)
def test_rejects_invalid_counts(m, n):
    with pytest.raises(ValueError):
        maximum_ignorance_p(m, n)


def test_accepts_numpy_integers():
    numpy = pytest.importorskip("numpy")
    got = maximum_ignorance_p(numpy.int64(0), numpy.int64(60))
    assert got == pytest.approx(0.011486, abs=5e-7)
