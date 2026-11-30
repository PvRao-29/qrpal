import math
import random
from decimal import Decimal, localcontext, Context
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}


def _m_clear(n, target):
    """The bound log(1 - target) / log(1 - 1/n) is at least 0.01 from a whole number (40-digit decimal logs)."""
    with localcontext(Context(prec=40)):
        b = (1 - Decimal(target)).ln() / (1 - 1 / Decimal(n)).ln()
        f = b - int(b)
        return min(f, 1 - f) >= Decimal("0.01")


def _cov_clear(n, alpha):
    """No ((n - j)/n)^n is within 1e-9 (relative) of alpha / 2 for the j near the boundary."""
    lq = math.log(alpha / 2)
    return all(abs(n * math.log1p(-j / n) - lq) > 1e-9 * abs(lq) for j in range(1, min(n, 60)))


def tests():
    rng = random.Random(4608)
    t = [
        fn("A single observation", "atom_at_max", 1, 1, expected=1.0, **T),
        fn("Two observations", "atom_at_max", 2, 1, expected=0.75, **T),
        fn("Ten observations", "atom_at_max", 10, 1, expected=1 - 0.9 ** 10, **T),
        fn("Ten observations, three tied at the top", "atom_at_max", 10, 3, expected=1 - 0.7 ** 10, **T),
        # (1 - 1/n)^n = exp(-1 - 1/(2n) - ...): at n = 1e15 equal to 1/e to 16 digits
        fn("A quadrillion observations", "atom_at_max", 10 ** 15, 1, expected=-math.expm1(-1), **T),
        fn("Every observation tied", "atom_at_max", 7, 7, expected=1.0, **T),
        # P(max* = 10, 4, 3, 2, 1) = 0.67232, 0.24992, 0.06752, 0.00992, 0.00032 (by hand): mean gap 2.0544,
        # mean squared gap 12.9664
        fn("Moments, worked example", "bootstrap_max_moments", [1, 2, 3, 4, 10],
           expected=[-2.0544, math.sqrt(12.9664 - 2.0544 ** 2)], **T),
        # P(max* = 10) = 1 - 0.5^4, P(2) = 0.5^4 - 0.25^4, P(1) = 0.25^4: mean gap 0.50390625, mean square 4.06640625
        fn("Moments with a tied maximum", "bootstrap_max_moments", [1, 2, 10, 10],
           expected=[-0.50390625, math.sqrt(4.06640625 - 0.50390625 ** 2)], **T),
        fn("Moments of one point", "bootstrap_max_moments", [5.0], expected=[0.0, 0.0], **T),
    ]
    t += [
        fn("A billion billion observations, seven tied", "atom_at_max", 10 ** 18, 7, hidden=True, **T),
        fn("A million observations", "atom_at_max", 10 ** 6, 1, hidden=True, **T),
        fn("Moments of 20000 uniforms", "bootstrap_max_moments", [round(rng.random(), 6) for _ in range(20000)],
           hidden=True, **T),
        fn("Moments of 500 normals", "bootstrap_max_moments", [round(rng.gauss(0, 1), 4) for _ in range(500)],
           hidden=True, **T),
        fn("Moments of coarse data with ties", "bootstrap_max_moments", [rng.randint(0, 9) for _ in range(60)],
           hidden=True, **T),
    ]

    F = {"tag": "Follow-up"}
    t += [
        # 0.99^10 = 0.904 >= 0.9 > 0.99^11 = 0.895
        fn("Follow-up: m out of 100", "m_out_of_n_size", 100, 0.1, expected=10, **F),
        fn("Follow-up: even one draw is too many", "m_out_of_n_size", 10, 0.05, expected=None, **F),
        fn("Follow-up: one observation", "m_out_of_n_size", 1, 0.5, expected=None, **F),
        fn("Follow-up: half the time", "m_out_of_n_size", 1000, 0.5, **F),
        fn("Follow-up: coverage, one observation", "basic_interval_coverage", 1, 0.05, expected=0.0, **F, **T),
        fn("Follow-up: coverage, two observations", "basic_interval_coverage", 2, 0.05, expected=0.5, **F, **T),
        fn("Follow-up: coverage, ten observations", "basic_interval_coverage", 10, 0.05, expected=0.875, **F, **T),
        fn("Follow-up: coverage, five observations", "basic_interval_coverage", 5, 0.05, expected=0.75, **F, **T),
        # j -> floor(-log(alpha / 2)) = 3 for alpha = 0.05: 1 - 1/8, however large n is
        fn("Follow-up: coverage, a trillion observations", "basic_interval_coverage", 10 ** 12, 0.05, expected=0.875,
           **F, **T),
    ]
    for i in range(3):
        while True:
            n, target = rng.choice([50, 10 ** 4, 10 ** 7, 10 ** 12]), round(rng.uniform(0.01, 0.9), 4)
            if 1 / n <= target and _m_clear(n, target):
                break
        t.append(fn(f"Follow-up: m out of n, hidden #{i + 1}", "m_out_of_n_size", n, target, hidden=True, **F))
    for i, (n, alpha) in enumerate([(30, 0.1), (119, 0.01), (2000, 0.2), (10 ** 6, 1e-6), (37, 0.5)]):
        assert _cov_clear(n, alpha)
        t.append(fn(f"Follow-up: coverage, hidden #{i + 1}", "basic_interval_coverage", n, alpha, hidden=True, **F, **T))
    return t
