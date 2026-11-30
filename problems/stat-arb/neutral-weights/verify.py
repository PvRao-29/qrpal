"""Independent oracle for the neutral-book problem, in exact Fractions.

Instead of the closed forms, one generic solver: the target (net dollars, or net beta) is an affine function g(k)
of the short-side scale k, so it is evaluated exactly at k = 0 and k = 1 on the scaled book and the root is
k = -g(0) / (g(1) - g(0)), accepted only if positive. The two-instrument hedge is solved by Gaussian elimination
with row swapping on the 2x2 system [[1, 1], [b1, b2]] h = -[sum w, sum w beta]. check() confirms on the reference
that the returned books are neutral, keep every long, and scale every short by the same factor.
"""
from fractions import Fraction as F


def _solve_scale(weights, target):
    W = [F(w) for w in weights]
    if not any(w < 0 for w in W):
        return None
    book = lambda k: [w * k if w < 0 else w for w in W]
    g0, g1 = target(book(F(0))), target(book(F(1)))
    if g1 == g0:
        return None
    k = -g0 / (g1 - g0)
    if k <= 0:
        return None
    return [float(v) for v in book(k)]


def dollar_neutral(weights):
    return _solve_scale(weights, lambda b: sum(b))


def beta_neutral(weights, betas):
    B = [F(b) for b in betas]
    return _solve_scale(weights, lambda b: sum(w * x for w, x in zip(b, B)))


def hedge_both(weights, betas, beta_1, beta_2):
    W, B = [F(w) for w in weights], [F(b) for b in betas]
    rows = [[F(1), F(1), -sum(W)], [F(beta_1), F(beta_2), -sum(w * b for w, b in zip(W, B))]]
    if rows[0][0] == 0 or abs(rows[1][0]) > abs(rows[0][0]):
        rows.reverse()
    f = rows[1][0] / rows[0][0]
    rows[1] = [a - f * c for a, c in zip(rows[1], rows[0])]
    if rows[1][1] == 0:
        return None
    h2 = rows[1][2] / rows[1][1]
    h1 = (rows[0][2] - rows[0][1] * h2) / rows[0][0]
    return [float(h1), float(h2)]


def check(ref):
    import random
    rng = random.Random(4)
    fails = []
    for trial in range(40):
        n = rng.randint(2, 30)
        w = [round(rng.uniform(-100, 100), 2) for _ in range(n)]
        b = [round(rng.uniform(0.2, 2.0), 2) for _ in range(n)]
        for name, out in (("dollar_neutral", ref["dollar_neutral"](w)), ("beta_neutral", ref["beta_neutral"](w, b))):
            if out is None:
                continue
            ks = {round(o / v, 9) for o, v in zip(out, w) if v < 0}
            if any(o != v for o, v in zip(out, w) if v > 0) or len(ks) != 1 or min(ks) <= 0:
                fails.append(f"{name} does not keep the longs and scale the shorts uniformly (trial {trial})")
            exp = sum(out) if name == "dollar_neutral" else sum(o * x for o, x in zip(out, b))
            if abs(exp) > 1e-9 * sum(abs(v) for v in w):
                fails.append(f"{name} leaves an exposure of {exp} (trial {trial})")
        h = ref["hedge_both"](w, b, 1.0, 0.5)
        if abs(sum(w) + h[0] + h[1]) > 1e-9 * sum(abs(v) for v in w) or \
           abs(sum(x * y for x, y in zip(w, b)) + h[0] + 0.5 * h[1]) > 1e-9 * sum(abs(v) for v in w):
            fails.append(f"hedge_both does not neutralise the book (trial {trial})")
    return fails
