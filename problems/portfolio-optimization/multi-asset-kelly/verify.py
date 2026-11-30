"""Independent oracle for multi-asset-kelly, in exact rational arithmetic plus 40-digit decimals.

- Kelly weights: the growth rate is concave and quadratic, so its maximiser is found by solving the gradient
  equation S w = mu - rf 1 exactly (Gauss-Jordan in fractions.Fraction); positive definiteness by exact leading
  principal minors.
- Growth rates are evaluated directly from the definition rf + w'(mu - rf) - w'Sw/2 at the exact weights
  f * w*, never through the formula rf + (f - f^2/2) H.
- Drawdown: the log-wealth drift m and variance rate s2 are computed exactly from the exact weights, and the
  first-passage probability of Brownian motion with drift through the level a = -log(level) is
  exp(-2 m a / s2), evaluated with decimal exp and ln (it is the limit of the finite-horizon reflection formula).

check(ref): the strong Markov property P(l1 l2) = P(l1) P(l2) (falling by l1 l2 means first falling by l1,
then by l2 from there); with rf = 0 the probability is unchanged when all mu are scaled together; and the
reported Kelly weights maximise growth against random perturbations."""
import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 40


def _q(x):
    return F(x)


def _pd(S):
    n = len(S)
    M = [row[:] for row in S]
    for c in range(n):
        if M[c][c] <= 0:
            return False
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return True


def _solve(M, b):
    n = len(M)
    G = [M[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = next(r for r in range(col, n) if G[r][col] != 0)
        G[col], G[piv] = G[piv], G[col]
        inv = 1 / G[col][col]
        G[col] = [x * inv for x in G[col]]
        for r in range(n):
            if r != col and G[r][col] != 0:
                f = G[r][col]
                G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [G[i][n] for i in range(n)]


def _kelly(mu, cov, rf):
    S = [[_q(v) for v in row] for row in cov]
    if not _pd(S):
        return None
    e = [_q(m) - _q(rf) for m in mu]
    return S, e, _solve(S, e)


def _growth(S, e, rf, w):
    n = len(w)
    return _q(rf) + sum(a * b for a, b in zip(w, e)) - sum(w[i] * S[i][j] * w[j] for i in range(n) for j in range(n)) / 2


def kelly_weights(mu, cov, rf):
    k = _kelly(mu, cov, rf)
    return None if k is None else [float(v) for v in k[2]]


def growth_rate(weights, mu, cov, rf):
    S = [[_q(v) for v in row] for row in cov]
    e = [_q(m) - _q(rf) for m in mu]
    return float(_growth(S, e, rf, [_q(v) for v in weights]))


def fractional_kelly_growth(mu, cov, rf, fraction):
    k = _kelly(mu, cov, rf)
    if k is None:
        return None
    S, e, w = k
    return float(_growth(S, e, rf, [_q(fraction) * v for v in w]))


def drawdown_probability(mu, cov, rf, fraction, level):
    k = _kelly(mu, cov, rf)
    if k is None:
        return None
    S, e, w = k
    x = [_q(fraction) * v for v in w]
    n = len(x)
    s2 = sum(x[i] * S[i][j] * x[j] for i in range(n) for j in range(n))
    m = _growth(S, e, rf, x)
    if fraction == 0 or all(abs(v) <= F(1e-12) for v in e):
        return 1.0 if rf < 0 else 0.0
    if m <= 0:
        return 1.0
    a = -Decimal(level).ln()
    expo = -2 * (Decimal(m.numerator) / Decimal(m.denominator)) * a / (Decimal(s2.numerator) / Decimal(s2.denominator))
    return float(expo.exp())


def check(ref):
    rng = random.Random(14)
    fails = []
    for trial in range(25):
        n = rng.randint(1, 6)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 2)]
        cov = [[sum(A[k][i] * A[k][j] for k in range(n + 2)) for j in range(n)] for i in range(n)]
        mu = [rng.uniform(0.0, 0.15) for _ in range(n)]
        rf = rng.choice([0.0, rng.uniform(-0.01, 0.04)])
        f = rng.uniform(0.1, 1.9)
        l1, l2 = rng.uniform(0.3, 0.95), rng.uniform(0.3, 0.95)
        p1, p2 = ref["drawdown_probability"](mu, cov, rf, f, l1), ref["drawdown_probability"](mu, cov, rf, f, l2)
        p12 = ref["drawdown_probability"](mu, cov, rf, f, l1 * l2)
        if not math.isclose(p12, p1 * p2, rel_tol=1e-9, abs_tol=1e-14):
            fails.append(f"trial {trial}: P(l1 l2) != P(l1) P(l2)")
        if rf == 0.0:
            c = rng.uniform(0.3, 3)
            if not math.isclose(ref["drawdown_probability"]([c * m for m in mu], cov, 0.0, f, l1), p1, rel_tol=1e-9):
                fails.append(f"trial {trial}: with rf = 0 the probability depends on the scale of mu")
        w = ref["kelly_weights"](mu, cov, rf)
        g = ref["growth_rate"](w, mu, cov, rf)
        for _ in range(20):
            p = [v + rng.gauss(0, 0.1) for v in w]
            if ref["growth_rate"](p, mu, cov, rf) > g + 1e-14:
                fails.append(f"trial {trial}: a perturbation of the Kelly weights grows faster")
                break
    return fails
