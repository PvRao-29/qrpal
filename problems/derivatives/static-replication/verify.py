"""Independent oracle for static replication, in exact rational arithmetic.

No slopes are computed. replicate / replicate_puts: the unknown quantities (bond, stock, one option per kink) are
found by solving the square linear system "the portfolio pays f(x) at x = 0, x_1, ..., x_m and x_m + 1" with
Gaussian elimination over fractions.Fraction (the floats are taken at their exact binary values); f(x_m + 1) uses
the final slope. replication_price: the exact value of that solved portfolio, priced leg by leg in 40-digit
decimals. check() tests that the reference's portfolio pays f at random points between and beyond the kinks."""
import random
from fractions import Fraction as Fr
from decimal import Decimal, localcontext, Context


def _solve(A, b):
    n = len(A)
    M = [row[:] + [bb] for row, bb in zip(A, b)]
    for c in range(n):
        p = next(i for i in range(c, n) if M[i][c] != 0)
        M[c], M[p] = M[p], M[c]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c] / M[c][c]
                M[i] = [a - f * bb for a, bb in zip(M[i], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def _system(xs, ys, final_slope, put):
    X = [Fr(x) for x in xs]
    Y = [Fr(y) for y in ys]
    pts = X + [X[-1] + 1]
    vals = Y + [Y[-1] + Fr(final_slope)]
    opt = (lambda k, p: max(k - p, 0)) if put else (lambda k, p: max(p - k, 0))
    A = [[Fr(1), p] + [opt(k, p) for k in X[1:]] for p in pts]
    return _solve(A, vals)


def replicate(xs, ys, final_slope):
    sol = _system(xs, ys, final_slope, False)
    return [float(sol[0]), float(sol[1]), [float(w) for w in sol[2:]]]


def replicate_puts(xs, ys, final_slope):
    sol = _system(xs, ys, final_slope, True)
    return [float(sol[0]), float(sol[1]), [float(w) for w in sol[2:]]]


def replication_price(xs, ys, final_slope, S, T, r, q, calls):
    sol = _system(xs, ys, final_slope, False)
    with localcontext(Context(prec=40)):
        S, T, r, q = map(Decimal, (S, T, r, q))
        dec = lambda f: Decimal(f.numerator) / Decimal(f.denominator)
        v = dec(sol[0]) * (-r * T).exp() + dec(sol[1]) * S * (-q * T).exp()
        v += sum(dec(w) * Decimal(c) for w, c in zip(sol[2:], calls))
        return float(v)


def check(ref):
    fails, rng = [], random.Random(5)
    for _ in range(30):
        m = rng.randint(0, 8)
        xs = [0.0]
        for _ in range(m):
            xs.append(xs[-1] + rng.uniform(1, 20))
        ys = [rng.uniform(-30, 30) for _ in range(m + 1)]
        fs = rng.uniform(-2, 2)
        f = lambda x: next((ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])
                            for i in range(m) if xs[i] <= x <= xs[i + 1]), ys[-1] + fs * (x - xs[-1]))
        for name, put in (("replicate", False), ("replicate_puts", True)):
            b, s, w = ref[name](xs, ys, fs)
            for x in [rng.uniform(0, xs[-1] * 1.5 + 10) for _ in range(20)]:
                port = b + s * x + sum(a * (max(k - x, 0) if put else max(x - k, 0)) for a, k in zip(w, xs[1:]))
                if abs(port - f(x)) > 1e-7 * (1 + abs(f(x))):
                    fails.append(f"{name} portfolio pays {port} at {x}, payoff is {f(x)}")
                    break
    return fails
