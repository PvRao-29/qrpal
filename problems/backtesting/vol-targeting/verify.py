"""Independent oracle for vol-targeting: exact window variances by the pairwise identity, the cap decided by
comparing squares (cap^2 against target^2 / (s^2 P)) in exact fractions, and a single 40-digit square root for the
weight; "all equal" is tested on the exact values, as the statement says. Realised volatility the same way."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _var(xs):
    n = len(xs)
    return sum((xs[i] - xs[j]) ** 2 for i in range(n) for j in range(i + 1, n)) / (n * (n - 1))


def _sqrt(fr):
    with localcontext() as c:
        c.prec = 40
        return D(fr.numerator).sqrt() / D(fr.denominator).sqrt()


def _weights(returns, window, target, P, cap):
    R, tg, P, cap = [F(r) for r in returns], F(target), F(P), F(cap)
    out = []
    for t in range(len(R)):
        if t < window:
            out.append(None)
            continue
        w = R[t - window:t]
        if max(w) == min(w):
            out.append(None)
            continue
        v2 = _var(w) * P
        if cap * cap <= tg * tg / v2:
            out.append(cap)
        else:
            out.append(("ratio", tg * tg / v2))
    return out


def _val(w):
    if w is None:
        return None
    if isinstance(w, tuple):
        with localcontext() as c:
            c.prec = 40
            return _sqrt(w[1])
    return D(w.numerator) / D(w.denominator)


def vol_target_weights(returns, window, target, periods_per_year, cap):
    return [None if w is None else float(_val(w)) for w in _weights(returns, window, target, periods_per_year, cap)]


def scaled_returns(returns, window, target, periods_per_year, cap):
    out = []
    with localcontext() as c:
        c.prec = 40
        for w, r in zip(_weights(returns, window, target, periods_per_year, cap), returns):
            out.append(None if w is None else float(_val(w) * D(r)))
    return out


def realised_vol(scaled, periods_per_year):
    xs = [F(x) for x in scaled if x is not None]
    if len(xs) < 2:
        return None
    return float(_sqrt(_var(xs) * F(periods_per_year)))


def covers(t):
    return len(t["args"][0]) <= 1500
