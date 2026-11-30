"""Independent oracle for Engle-Granger, in exact rational arithmetic, by Frisch-Waugh-Lovell and Gram-Schmidt.

Step 1 is OLS by Cramer's rule in Fractions, so the residual spread is exact (a perfectly collinear pair has
residuals exactly zero). Step 2 never forms X'X: the columns other than e_{t-1} (lagged changes, and the constant in
the follow-up) are orthogonalised by exact (unnormalised) Gram-Schmidt; e_{t-1} and the response are projected off
them. By FWL, gamma = <q, r> / <q, q> with q the residualised e_{t-1} and r the residualised response,
se(gamma)^2 = s^2 / <q, q>, and RSS = |r|^2 - gamma^2 <q, q>. So t^2 = gamma^2 <q, q> (m - k) / RSS is exact, and
only its square root is taken, in 50-digit decimals. A zero RSS (perfect fit) or a q of zero (collinear columns)
gives None, as do the reference's tolerance rules, which only differ from exact zero by rounding.
check() tests on the reference that the statistic is invariant to rescaling the series and that the Engle-Granger
statistic does not depend on which leg is quoted in cents.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _dot(a, b):
    return sum(u * v for u, v in zip(a, b))


def _residualise(vec, basis):
    for q in basis:
        qq = _dot(q, q)
        if qq:
            vec = [v - _dot(vec, q) / qq * w for v, w in zip(vec, q)]
    return vec


def _adf(series, lags, const):
    s = [F(v) for v in series]
    n, p = len(s), lags
    d = [s[t] - s[t - 1] for t in range(1, n)]
    ts = list(range(p + 1, n))
    m, k = len(ts), p + 1 + (1 if const else 0)
    if m - k < 1:
        return None
    others = [[d[t - 1 - j] for t in ts] for j in range(1, p + 1)] + ([[F(1)] * m] if const else [])
    basis = []
    for col in others:
        o = _residualise(col, basis)
        if not any(o):
            return None                         # collinear columns
        basis.append(o)
    q = _residualise([s[t - 1] for t in ts], basis)
    r = _residualise([d[t - 1] for t in ts], basis)
    qq = _dot(q, q)
    if qq == 0:
        return None
    gamma = _dot(q, r) / qq
    rss = _dot(r, r) - gamma * gamma * qq
    if rss == 0:
        return None
    t2 = gamma * gamma * qq * (m - k) / rss
    with localcontext() as c:
        c.prec = 50
        t = (D(t2.numerator) / D(t2.denominator)).sqrt()
        return float(t if gamma >= 0 else -t)


def adf_stat(series, lags):
    return _adf(series, lags, False)


def adf_stat_const(series, lags):
    return _adf(series, lags, True)


def engle_granger(y, x, lags):
    n = len(x)
    if n < 2:
        return None
    X, Y = [F(v) for v in x], [F(v) for v in y]
    sx, sy, sxx, sxy = sum(X), sum(Y), _dot(X, X), _dot(X, Y)
    det = n * sxx - sx * sx
    if det == 0:
        return None
    alpha, beta = (sy * sxx - sx * sxy) / det, (n * sxy - sx * sy) / det
    e = [v - alpha - beta * u for u, v in zip(X, Y)]
    if not any(e):
        return None
    t = _adf(e, lags, False)
    return None if t is None else [float(beta), float(alpha), t]


def check(ref):
    import random
    rng = random.Random(12)
    fails = []
    for trial in range(15):
        n, p = rng.randint(30, 150), rng.randint(0, 3)
        v, s = 0.0, []
        for _ in range(n):
            v = 0.8 * v + rng.gauss(0, 1)
            s.append(round(v, 3))
        a, b = ref["adf_stat"](s, p), ref["adf_stat"]([7 * u for u in s], p)
        if abs(a - b) > 1e-8 * abs(a):
            fails.append(f"adf_stat changes when the series is rescaled (trial {trial})")
        x = [round(40 + rng.gauss(0, 3), 2) for _ in range(n)]
        y = [round(1.5 * u + w, 2) for u, w in zip(x, s)]
        t1 = ref["engle_granger"](y, x, p)[2]
        t2 = ref["engle_granger"](y, [100 * u for u in x], p)[2]
        if abs(t1 - t2) > 1e-7 * abs(t1):
            fails.append(f"the EG statistic depends on the units of x (trial {trial})")
    return fails
