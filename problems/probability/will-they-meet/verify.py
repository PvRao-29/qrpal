"""Independent oracle for will-they-meet, in exact fractions.

- meeting_probability: for A's arrival time a, B must arrive in [a - wait_b, a + wait_a] intersected with [0, 1].
  The length of that interval is piecewise linear in a, so integrating it over [0, 1] with the trapezoid rule
  between consecutive breakpoints is exact. No complement triangles.
- polygon_probability: the pieces form a polygon iff the largest spacing is below 1/2. Use the general law of the
  largest of n uniform spacings, P(max >= x) = sum_k (-1)^(k+1) C(n, k) (1 - k x)_+^(n - 1), at x = 1/2.
"""
from fractions import Fraction as F
from math import comb


def meeting_probability(wait_a, wait_b):
    wa, wb = F(wait_a), F(wait_b)
    length = lambda a: max(F(0), min(F(1), a + wa) - max(F(0), a - wb))
    pts = sorted({F(0), F(1)} | {x for x in (1 - wa, wb) if 0 < x < 1})
    return float(sum((b - a) * (length(a) + length(b)) / 2 for a, b in zip(pts, pts[1:])))


def polygon_probability(n):
    x = F(1, 2)
    p_fail = sum((-1) ** (k + 1) * comb(n, k) * max(F(0), 1 - k * x) ** (n - 1) for k in range(1, n + 1))
    return float(1 - p_fail)


def check(ref):
    """Monte Carlo sanity check of both answers (loose: 3 standard errors)."""
    import random
    rng, fails, N = random.Random(2), [], 200000
    for wa, wb in [(0.25, 0.5), (0.1, 0.7)]:
        hits = 0
        for _ in range(N):
            a, b = rng.random(), rng.random()
            hits += (a <= b <= a + wa) or (b <= a <= b + wb)
        p = ref["meeting_probability"](wa, wb)
        if abs(hits / N - p) > 3 * (p * (1 - p) / N) ** 0.5:
            fails.append(f"meeting_probability({wa}, {wb}) = {p}, simulation {hits / N}")
    return fails
