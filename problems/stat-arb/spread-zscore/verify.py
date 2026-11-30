"""Independent oracle for the spread z-score, in exact arithmetic.

Spreads use Fraction(beta) and Fraction prices, so every window's mean and sample variance are exact (a flat window
is exactly flat); the z-score is sign(d) sqrt(d^2 / var) with a 50-digit decimal square root.

inclusive_z is not computed from the formula: the oracle builds an actual window. It takes w - 1 points with mean 0
and sample standard deviation 1 (equally spaced, rescaled in decimal), sets today's value to z, and computes
today's z-score against all w points from the definition. max_abs_z is that construction with z = 10^40.
check() asserts the cap on the reference: no included z-score exceeds (w - 1) / sqrt(w) in absolute value.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _dz(num2_sign, num2, var):
    with localcontext() as c:
        c.prec = 50
        q = num2 / var
        r = (D(q.numerator) / D(q.denominator)).sqrt()
        return float(r if num2_sign >= 0 else -r)


def spread_zscores(y, x, beta, window, include_today):
    b = F(beta)
    s = [F(v) - b * F(u) for u, v in zip(x, y)]
    out = []
    for t in range(len(s)):
        lo = t - window + 1 if include_today else t - window
        if lo < 0:
            out.append(None)
            continue
        w = s[lo:t + 1] if include_today else s[lo:t]
        m = sum(w) / window
        var = sum((v - m) ** 2 for v in w) / (window - 1)
        if var == 0:
            out.append(None)
            continue
        d = s[t] - m
        out.append(_dz(1 if d >= 0 else -1, d * d, var))
    return out


def _incl(z, window):
    with localcontext() as c:
        c.prec = 60
        k = window - 1
        pts = [D(i) - D(k - 1) / 2 for i in range(k)]             # mean 0
        sd = (sum(p * p for p in pts) / (k - 1)).sqrt()
        pts = [p / sd for p in pts] + [z]                        # sample sd 1, then today
        m = sum(pts) / window
        var = sum((p - m) ** 2 for p in pts) / (window - 1)
        return (pts[-1] - m) / var.sqrt()


def inclusive_z(z_excluded, window):
    with localcontext() as c:
        c.prec = 60
        return float(_incl(D(repr(float(z_excluded))), window))


def max_abs_z(window):
    if window == 2:            # with one other point there is no "excluded" score; the window of two is +-1/sqrt(2)
        with localcontext() as c:
            c.prec = 50
            return float(1 / D(2).sqrt())
    with localcontext() as c:
        c.prec = 60
        return float(_incl(D(10) ** 40, window))


def check(ref):
    import random
    rng = random.Random(5)
    fails = []
    for trial in range(30):
        w = rng.randint(2, 30)
        n = rng.randint(w, 120)
        y = [round(rng.gauss(0, 1) * (10 if rng.random() < 0.05 else 1), 3) for _ in range(n)]
        cap = (w - 1) / w ** 0.5
        for z in ref["spread_zscores"](y, [0.0] * n, 0.0, w, True):
            if z is not None and abs(z) > cap * (1 + 1e-12):
                fails.append(f"an included z-score {z} exceeds the cap {cap} for window {w}")
                break
    return fails
