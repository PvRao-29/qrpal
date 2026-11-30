"""Independent oracle for the locomotive problem. No hockey-stick identity and no E[max] formula.

- MLE: scan the exact likelihood 1 / C(N, k) over N >= max and take the argmax.
- Unbiased estimator: build g(j) from the unbiasedness equations themselves. For each N >= k,
      sum_{j=k}^{N} g(j) P(max = j | N) = N,   P(max = j | N) = C(j - 1, k - 1) / C(N, k),
  which for N = k, k + 1, ... determines g(k), g(k + 1), ... one at a time (exact fractions). Evaluate g(max).
- Continuous: E[max] = integral over [0, theta] of P(max > x) = 1 - (x / theta)^n, by composite Simpson on a fine
  grid; the unbiased constant is 1 / E[max] at theta = 1.
"""
from fractions import Fraction
from math import comb


def estimate_n(serials):
    k, m = len(serials), max(serials)
    lik = {N: Fraction(1, comb(N, k)) for N in range(m, m + 50)}
    mle = max(lik, key=lambda N: (lik[N], -N))
    g, acc = {}, Fraction(0)                    # acc = sum_{j < N} g(j) C(j - 1, k - 1)
    for N in range(k, m + 1):
        g[N] = (N * comb(N, k) - acc) / comb(N - 1, k - 1)
        acc += g[N] * comb(N - 1, k - 1)
    return [mle, float(g[m])]


def _simpson(f, a, b, steps=200000):
    h = (b - a) / steps
    s = f(a) + f(b) + 4 * sum(f(a + (2 * i - 1) * h) for i in range(1, steps // 2 + 1)) \
        + 2 * sum(f(a + 2 * i * h) for i in range(1, steps // 2))
    return s * h / 3


def expected_sample_max(n, theta):
    return _simpson(lambda x: 1 - (x / theta) ** n, 0.0, float(theta))


def unbiased_theta(xs):
    return max(xs) / expected_sample_max(len(xs), 1.0)


TOLERANCE = {"rtol": 1e-9, "atol": 1e-12}


def check(ref):
    """Unbiasedness of the reference's discrete estimator, by exact enumeration of every sample for small N."""
    from itertools import combinations
    fails = []
    for N, k in [(6, 1), (7, 2), (8, 3), (9, 4)]:
        samples = list(combinations(range(1, N + 1), k))
        mean = sum(Fraction(ref["estimate_n"](list(s))[1]).limit_denominator(10 ** 9) for s in samples) / len(samples)
        if mean != N:
            fails.append(f"the unbiased estimate averages {float(mean)} over every sample, not N = {N} (k = {k})")
    return fails
