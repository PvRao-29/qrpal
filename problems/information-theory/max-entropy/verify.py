"""Independent oracle for maximum entropy and minimum relative entropy with a mean constraint.

- Up to 3 support points (and the 4 points of n = 3): maximise the objective directly over the feasible set, with
  no exponential family. The constraints leave one free coordinate for 3 points (two for 4), and the objective is
  concave along them, so the maximiser is found by bisection on the sign of the directional derivative (nested:
  for 4 points the outer derivative is taken at the inner maximiser, by the envelope theorem). Two points: the
  constraints alone fix p.
- More points: the dual in 30-digit decimals. p_k proportional to q_k exp(lam x_k) with lam the root of
  sum (x_k - m) q_k exp(lam x_k) = 0, found by Newton's method safeguarded by a bracket (the reference bisects in
  doubles from the near end of the range).
- Ends of the range and impossible targets follow the statement's rules (checked by hand, not by the dual).

check() certifies optimality of the reference's answers without the exponential form: for random triples
i < j < k the move d = (k - j) e_i - (k - i) e_j + (j - i) e_k keeps both constraints, and the objective must not
increase in either direction along it. Also: the mean constraint holds, n/2 gives the uniform distribution, and
reflecting m -> n - m reverses the answer.
"""
import math
from decimal import Decimal as D, getcontext

getcontext().prec = 30


def _bisect_sign(f, lo, hi, iters=200):
    """root of a decreasing f on (lo, hi), evaluated at interior points only."""
    for _ in range(iters):
        mid = (lo + hi) / 2
        if mid in (lo, hi):
            break
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _primal3(xs, q, m):
    """3 points: p = base + c * d over the feasible segment; maximise -sum p ln(p/q)."""
    (x0, x1, x2) = xs
    # direction keeping sum and mean: d = (x2 - x1, -(x2 - x0), x1 - x0)
    d = [x2 - x1, -(x2 - x0), x1 - x0]
    # a feasible point: mix the two points around m among {x0, x2} (x0 < x1 < x2 after sorting)
    w2 = (m - x0) / (x2 - x0)
    base = [1 - w2, 0.0, w2]
    lo = max(-base[k] / d[k] for k in range(3) if d[k] > 0)
    hi = min(-base[k] / d[k] for k in range(3) if d[k] < 0)
    p = lambda c: [base[k] + c * d[k] for k in range(3)]
    slope = lambda c: -math.fsum(d[k] * math.log(p(c)[k] / q[k]) for k in range(3))
    return p(_bisect_sign(slope, lo, hi))


def _primal4(m):
    """n = 3, uniform prior: free (c2, c3) with p1 = m - 2c2 - 3c3, p0 = 1 - m + c2 + 2c3."""
    def p(c2, c3):
        return [1 - m + c2 + 2 * c3, m - 2 * c2 - 3 * c3, c2, c3]

    def inner(c3):
        lo = max(0.0, m - 1 - 2 * c3)                  # p0 >= 0
        hi = (m - 3 * c3) / 2                           # p1 >= 0
        g = lambda c2: -(math.log(p(c2, c3)[0]) - 2 * math.log(p(c2, c3)[1]) + math.log(c2))
        return _bisect_sign(g, lo, hi)

    def outer_slope(c3):
        c2 = inner(c3)
        v = p(c2, c3)
        return -(2 * math.log(v[0]) - 3 * math.log(v[1]) + math.log(v[3]))

    c3 = _bisect_sign(outer_slope, max(0.0, m - 2), m / 3)     # the c3 for which some c2 is feasible
    return p(inner(c3), c3)


def _dual(xs, q, m):
    X = [D(x) for x in xs]
    Q = [D(v) for v in q]
    M = D(m)
    lam, lo, hi = D(0), -(D(10) ** 4), D(10) ** 4

    def fs(l):
        # shift exponent by the largest value of l * (x - M) for stability
        e = [l * (x - M) for x in X]
        s = max(e)
        w = [qk * (ek - s).exp() for qk, ek in zip(Q, e)]
        f = sum(wk * (x - M) for wk, x in zip(w, X))
        fp = sum(wk * (x - M) ** 2 for wk, x in zip(w, X))
        return f, fp, w

    for _ in range(400):
        f, fp, _ = fs(lam)
        if f > 0:
            hi = lam
        else:
            lo = lam
        step = lam - f / fp if fp > 0 else (lo + hi) / 2
        if abs(step - lam) <= D("1e-26") * (1 + abs(lam)) or hi - lo < D("1e-25"):
            break
        lam = step if lo < step < hi else (lo + hi) / 2
    _, _, w = fs(lam)
    z = sum(w)
    return [float(v / z) for v in w]


def _solve(xs, q, m):
    lo_x, hi_x = min(xs), max(xs)
    if m < lo_x or m > hi_x:
        return None
    if lo_x == hi_x:
        return list(q)
    if m in (lo_x, hi_x):
        tot = sum(qk for x, qk in zip(xs, q) if x == m)
        return [qk / tot if x == m else 0.0 for x, qk in zip(xs, q)]
    if len(xs) == 2:
        w1 = (m - xs[0]) / (xs[1] - xs[0])
        return [1 - w1, w1]
    if len(xs) == 3 and len(set(xs)) == 3:
        order = sorted(range(3), key=lambda k: xs[k])
        p = _primal3([xs[k] for k in order], [q[k] for k in order], m)
        out = [0.0] * 3
        for pos, k in enumerate(order):
            out[k] = p[pos]
        return out
    return _dual(xs, q, m)


def maxent_mean(n, m):
    if n == 3 and 0 < m < 3:
        return _primal4(m)
    return _solve(list(range(n + 1)), [1.0 / (n + 1)] * (n + 1), m)


def tilt_to_mean(values, prior, m):
    return _solve(values, prior, m)


TOLERANCE = {"rtol": 1e-9, "atol": 1e-12}


def check(ref):
    import random
    rng = random.Random(77)
    fails = []
    for trial in range(80):
        n = rng.randint(2, 30)
        m = round(rng.uniform(0.01, n - 0.01), 4)
        p = ref["maxent_mean"](n, m)
        if not math.isclose(sum(k * v for k, v in enumerate(p)), m, rel_tol=1e-9, abs_tol=1e-12):
            fails.append(f"mean constraint fails for n={n}, m={m}")
        r = ref["maxent_mean"](n, n - m)
        if any(not math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-14) for a, b in zip(p, reversed(r))):
            fails.append(f"reflection m -> n - m does not reverse the answer (n={n}, m={m})")
        H = lambda v: -math.fsum(x * math.log(x) for x in v if x > 0)
        h0 = H(p)
        for _ in range(10):
            i, j, k = sorted(rng.sample(range(n + 1), 3))
            d = [0.0] * (n + 1)
            d[i], d[j], d[k] = k - j, -(k - i), j - i
            room = min(p[t] / abs(d[t]) for t in (i, j, k))
            eps = 1e-3 * room
            for sgn in (1, -1):
                v = [x + sgn * eps * dx for x, dx in zip(p, d)]
                if H(v) > h0 + 1e-13:
                    fails.append(f"entropy increases along a feasible direction (n={n}, m={m})")
    for n in (1, 2, 5, 10):
        u = ref["maxent_mean"](n, n / 2)
        if any(abs(x - 1 / (n + 1)) > 1e-12 for x in u):
            fails.append(f"mean n/2 is not uniform for n={n}")
    return fails
