"""Independent oracle for the spurious-regression problem.

Part 1 by explicit matrices, without the tail-sum identity or the trace formulas: build Sigma_st = min(s, t), the
design A = [1, x], the slope row c' of (A'A)^{-1} A' and the hat matrix H = A (A'A)^{-1} A'; then
Var(bhat) = sigma^2 c' Sigma c and E[RSS] = sigma^2 tr((I - H) Sigma), as double sums. Exact fractions for
n <= 60, math.fsum beyond (n <= 1500; larger inputs are skipped).

Follow-up by enumeration and interpolation. For n = 1..8 the three moments are computed exactly by enumerating
every step sequence of a distribution with the right moments: steps in {-1, +1} for E[Sxy^2] (only second moments
matter), and steps sqrt(3) * {-1, 0, +1} with probabilities 1/6, 2/3, 1/6 (variance 1, fourth moment 3, as for a
normal) for E[Sxx] and E[Sxx^2]. n^2 times each moment is a polynomial in n of degree at most 6 (sums over index
ranges, with at most two 1/n factors from centring); it is interpolated through n = 1..7, confirmed at n = 8,
and evaluated at the requested n, exactly."""
import itertools
import math
from fractions import Fraction


def _part1(xs):
    n = len(xs)
    if n < 3 or max(xs) == min(xs):
        return None
    exact = n <= 60
    X = [Fraction(v) for v in xs] if exact else list(xs)
    one = Fraction(1) if exact else 1.0
    s1, sx, sxx = n * one, sum(X), sum(v * v for v in X)
    det = s1 * sxx - sx * sx
    inv = [[sxx / det, -sx / det], [-sx / det, s1 / det]]
    rows = [[one, v] for v in X]
    c = [inv[1][0] * r[0] + inv[1][1] * r[1] for r in rows]                 # slope row of (A'A)^-1 A'
    g = [[inv[i][0] * r[0] + inv[i][1] * r[1] for i in range(2)] for r in rows]

    def H(i, j):
        return rows[i][0] * g[j][0] + rows[i][1] * g[j][1]

    if exact:
        var = sum(c[s] * c[t] * (min(s, t) + 1) for s in range(n) for t in range(n))     # 0-based indices
        rss = sum(((1 if i == j else 0) - H(i, j)) * (min(i, j) + 1) for i in range(n) for j in range(n))
    else:
        var = math.fsum(c[s] * c[t] * (min(s, t) + 1) for s in range(n) for t in range(n))
        rss = math.fsum(((1 if i == j else 0) - H(i, j)) * (min(i, j) + 1) for i in range(n) for j in range(n))
    return n, var, rss, sxx - sx * sx / n


def rw_slope_variance(xs, sigma):
    p = _part1(xs)
    return None if p is None else float(p[1]) * sigma * sigma


def rw_naive_variance(xs, sigma):
    p = _part1(xs)
    if p is None:
        return None
    n, var, rss, sxxc = p
    return float(rss / (n - 2) / sxxc) * sigma * sigma


def rw_variance_ratio(xs):
    p = _part1(xs)
    if p is None:
        return None
    n, var, rss, sxxc = p
    return float(var / (rss / (n - 2) / sxxc))


def _centred(path):
    n = len(path)
    m = sum(path) / Fraction(n)
    return [v - m for v in path]


def _walk(steps):
    out, s = [], 0
    for v in steps:
        s += v
        out.append(s)
    return out


def _moments_small(n):
    e1 = e2 = Fraction(0)
    for steps in itertools.product((-1, 0, 1), repeat=n):
        pr = Fraction(1)
        for v in steps:
            pr *= Fraction(2, 3) if v == 0 else Fraction(1, 6)
        d = _centred(_walk(steps))
        sxx = 3 * sum(v * v for v in d)                      # steps are sqrt(3) * v
        e1 += pr * sxx
        e2 += pr * sxx * sxx
    exy = Fraction(0)
    signs = list(itertools.product((-1, 1), repeat=n))
    cx = [_centred(_walk(s)) for s in signs]
    raw = [_walk(s) for s in signs]
    for a in cx:
        for b in raw:
            v = sum(p * q for p, q in zip(a, b))
            exy += v * v
    exy /= len(signs) ** 2
    return e1, e2, exy


_TABLE = None


def _table():
    global _TABLE
    if _TABLE is None:
        _TABLE = {n: _moments_small(n) for n in range(1, 9)}
    return _TABLE


def _interp(points, x):
    total = Fraction(0)
    for i, (xi, yi) in enumerate(points):
        w = Fraction(1)
        for j, (xj, _) in enumerate(points):
            if j != i:
                w *= Fraction(x - xj, xi - xj)
        total += yi * w
    return total


def rw_moments(n, sigma_x, sigma_y):
    tab = _table()
    out = []
    for k in range(3):
        pts = [(m, m * m * tab[m][k]) for m in range(1, 8)]
        if _interp(pts, 8) != 64 * tab[8][k]:
            raise AssertionError("n^2 * moment is not a degree-6 polynomial")
        out.append(_interp(pts, n) / (n * n))
    vx, vy = Fraction(sigma_x) ** 2, Fraction(sigma_y) ** 2
    return [float(vx * out[0]), float(vx * vx * out[1]), float(vx * vy * out[2])]


def covers(t):
    if t["call"] == "rw_moments":
        return True
    return len(t["args"][0]) <= 1500


def check(ref):
    """The variance ratio does not depend on sigma, rescaling x, or shifting x; a straight-line regressor
    gives a ratio growing linearly in n."""
    import random
    rng = random.Random(4)
    fails = []
    x = [round(rng.gauss(0, 1), 3) for _ in range(50)]
    r = ref["rw_variance_ratio"](x)
    if not math.isclose(r, ref["rw_variance_ratio"]([3 * v + 7 for v in x]), rel_tol=1e-9):
        fails.append("ratio should be invariant to x -> 3x + 7")
    if not math.isclose(ref["rw_slope_variance"](x, 2.0) / ref["rw_naive_variance"](x, 2.0), r, rel_tol=1e-9):
        fails.append("ratio should be slope variance / naive variance")
    rs = [ref["rw_variance_ratio"](list(range(n))) / n for n in (200, 400, 800)]
    if not (abs(rs[1] - rs[0]) < 0.01 * rs[0] and abs(rs[2] - rs[1]) < 0.01 * rs[0]):
        fails.append(f"trend regressor: ratio / n should settle: {rs}")
    return fails
