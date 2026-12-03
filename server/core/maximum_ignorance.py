"""Maximum-ignorance probability for an event that rarely occurs.

Nassim Nicholas Taleb, "Maximum Ignorance Probability and Rare Events",
arXiv:2612.03869.

For ``m`` events in ``n`` i.i.d. Bernoulli trials, the estimator is the
median of ``Beta(m + 1, n - m)``. It is the unique probability that makes
the observed count a median outcome of the binomial, i.e. the root of

    F_p(m) = P(X <= m) = 1/2,    X ~ Binomial(n, p),

for ``m < n``, and it is ``1`` when ``m = n``. With no events it is exact:

    p_0 = 1 - 2 ** (-1 / n)  ≈  ln(2) / n.

The trials are assumed independent and identically distributed. A
non-stationary mean (a climate trend, for example) has to be removed
before the annual indicators are counted. This function does not detrend.

The probability is the root of the binomial CDF, evaluated in log space.
That is equation (1) of the paper (and the median of the beta law in
equation (2)). The base service image does not install SciPy, so the
root is computed directly.
"""

from __future__ import annotations

import math
from numbers import Integral


def maximum_ignorance_p(m: int, n: int) -> float:
    """Return Taleb's maximum-ignorance probability for ``m`` events in ``n`` trials.

    Parameters
    ----------
    m:
        Observed event count. Integer, ``0 <= m <= n``.
    n:
        Number of independent trials. Integer, ``n >= 1``.
        In the parametric actuary this is the number of years, never days.

    Raises
    ------
    ValueError
        If ``m`` or ``n`` is not an integer in that range. ``bool`` is rejected.
    """
    if isinstance(m, bool) or isinstance(n, bool):
        raise ValueError("m and n must be integers, not bool")
    if not isinstance(m, Integral) or not isinstance(n, Integral):
        raise ValueError("m and n must be integers")

    m = int(m)
    n = int(n)
    if n <= 0:
        raise ValueError("n must be a positive integer")
    if m < 0 or m > n:
        raise ValueError("m must satisfy 0 <= m <= n")
    if m == n:
        return 1.0
    if m == 0:
        # Median of Beta(1, n): (1 - p)^n = 1/2.
        return 1.0 - math.pow(2.0, -1.0 / n)
    return _median_binomial_root(m, n)


def _binomial_cdf_leq(m: int, n: int, p: float) -> float:
    """P(X <= m) for X ~ Binomial(n, p), in log space."""
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 1.0 if m >= n else 0.0

    # term(k+1) / term(k) = (n - k) / (k + 1) * p / (1 - p)
    log_term = n * math.log1p(-p)
    terms = [log_term]
    log_odds = math.log(p) - math.log1p(-p)
    for k in range(m):
        log_term += math.log(n - k) - math.log(k + 1) + log_odds
        terms.append(log_term)

    peak = max(terms)
    return math.exp(peak) * sum(math.exp(term - peak) for term in terms)


def _median_binomial_root(m: int, n: int) -> float:
    """Root of F_p(m) = 1/2. Equals the median of Beta(m + 1, n - m)."""
    lo = 0.0
    hi = 1.0
    for _ in range(80):
        if hi - lo <= 1e-15:
            break
        mid = 0.5 * (lo + hi)
        # F_p(m) is strictly decreasing in p.
        if _binomial_cdf_leq(m, n, mid) > 0.5:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
