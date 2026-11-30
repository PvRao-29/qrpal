"""Independent oracle for the OU band problem: quadrature and numerical maximisation instead of series and a root.

In 34-digit decimal arithmetic. E[tau_a] = (2 sqrt(pi) / kappa) int_0^u exp(t^2) dt is integrated by Romberg's
method (Simpson refined to 2^12 panels with Richardson extrapolation), not by the Taylor series of the reference.
The optimal half-width maximises (2a - c) / E[tau_a] by golden-section search to 1e-22, with no use of Dawson's
function or the first-order condition; the optimal rate is the objective at that point.
check() verifies the symmetry step of the derivation on the reference: its passage time must equal the
unsymmetrised integral sqrt(2 pi) int_{-A}^{A} e^{w^2/2} Phi(w) dw / kappa (A = a / s, s = sigma / sqrt(2 kappa)),
computed by Simpson's rule in floats with Phi from math.erfc.
"""
import math
from decimal import Decimal as D, localcontext

PREC = 34


def _romberg(u):
    """int_0^u exp(t^2) dt."""
    if u == 0:
        return D(0)
    f = lambda t: (t * t).exp()
    rows, n = [[(f(D(0)) + f(u)) * u / 2]], 1
    for level in range(1, 14):
        n *= 2
        h = u / n
        mids = sum(f(h * (2 * i + 1)) for i in range(n // 2))
        row = [rows[-1][0] / 2 + h * mids]
        for j in range(1, level + 1):
            row.append(row[j - 1] + (row[j - 1] - rows[-1][j - 1]) / (4 ** j - 1))
        if abs(row[-1] - rows[-1][-1]) <= D(10) ** -27 * abs(row[-1]):
            return row[-1]
        rows.append(row)
    return rows[-1][-1]


def _sqrt_pi():
    return D("1.772453850905516027298167483341145182797549456122387128213807789852911284591025748")


def _tau(a, kappa, sigma):
    return 2 * _sqrt_pi() * _romberg(a * kappa.sqrt() / sigma) / kappa


def passage_time(a, kappa, sigma):
    with localcontext() as c:
        c.prec = PREC
        return float(_tau(D(repr(a)), D(repr(kappa)), D(repr(sigma))))


def profit_rate(a, cost, kappa, sigma):
    with localcontext() as c:
        c.prec = PREC
        A = D(repr(a))
        return float((2 * A - D(repr(cost))) / _tau(A, D(repr(kappa)), D(repr(sigma))))


def optimal_band(cost, kappa, sigma):
    with localcontext() as c:
        c.prec = PREC
        C, K, S = D(repr(cost)), D(repr(kappa)), D(repr(sigma))
        R = lambda a: (2 * a - C) / _tau(a, K, S)
        scale = S / K.sqrt()
        lo, hi = C / 2, C / 2 + 6 * scale        # the optimum is beyond c/2 (the rate is negative below it)
        g = (D(5).sqrt() - 1) / 2
        x1, x2 = hi - g * (hi - lo), lo + g * (hi - lo)
        f1, f2 = R(x1), R(x2)
        while hi - lo > D(10) ** -22 * scale:
            if f1 > f2:
                hi, x2, f2 = x2, x1, f1
                x1 = hi - g * (hi - lo)
                f1 = R(x1)
            else:
                lo, x1, f1 = x1, x2, f2
                x2 = lo + g * (hi - lo)
                f2 = R(x2)
        a = (lo + hi) / 2
        return [float(a), float(R(a))]


def check(ref):
    fails = []
    for a, kappa, sigma in ((1.0, 1.0, 1.0), (0.3, 5.0, 0.7), (2.5, 0.8, 1.1), (0.05, 30.0, 0.2), (4.0, 2.0, 1.5)):
        s = sigma / math.sqrt(2 * kappa)
        A = a / s
        n = 40000
        h = 2 * A / n
        f = lambda w: math.exp(w * w / 2) * 0.5 * math.erfc(-w / math.sqrt(2))
        tot = f(-A) + f(A) + sum((4 if i % 2 else 2) * f(-A + i * h) for i in range(1, n))
        want = math.sqrt(2 * math.pi) * tot * h / 3 / kappa
        got = ref["passage_time"](a, kappa, sigma)
        if abs(got - want) > 1e-9 * want:
            fails.append(f"passage_time({a}, {kappa}, {sigma}) = {got}, unsymmetrised integral gives {want}")
    return fails
