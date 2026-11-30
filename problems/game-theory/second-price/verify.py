"""Independent oracle for second-price, by the tail-sum formula E[X] = int_0^inf P(X > t) dt in exact rational
polynomial arithmetic (inputs read as the decimals they are written as), not by virtual values.

- Part 1: P(win) * value minus the expected payment, where payment = Y 1{Y < B} and
  E[Y 1{Y < B}] = int_0^B P(t < Y < B) dt = int_0^B (B^(n-1) - t^(n-1)) dt.
- Part 2: revenue R = max(r, second-highest) when the highest is >= r, else 0. For t < r, P(R > t) = P(max >= r)
  = 1 - r^n; for t >= r, P(R > t) = P(at least two values > t) = 1 - t^n - n t^(n-1) (1 - t). Integrate exactly.
- Follow-up: the seller's payoff as an exact polynomial in r (same tail sums, symbolic in r), maximised by
  bisection on the sign of its derivative over [0, 1], evaluated exactly.
"""
from fractions import Fraction as Fr


def _q(x):
    return Fr(repr(x)) if isinstance(x, float) else Fr(x)


def _int_pow(k, a, b):
    """int_a^b t^k dt."""
    return (b ** (k + 1) - a ** (k + 1)) / (k + 1)


def bidder_utility(value, bid, n):
    v, B = _q(value), min(_q(bid), Fr(1))
    p_win = B ** (n - 1)
    pay = p_win * B - _int_pow(n - 1, Fr(0), B)          # int_0^B (B^(n-1) - t^(n-1)) dt
    return float(v * p_win - pay)


def _revenue(n, r):
    low = r * (1 - r ** n)                                 # int_0^r (1 - r^n) dt
    high = (1 - r) - _int_pow(n, r, Fr(1)) - n * (_int_pow(n - 1, r, Fr(1)) - _int_pow(n, r, Fr(1)))
    return low + high


def expected_revenue(n, reserve):
    return float(_revenue(n, _q(reserve)))


def _poly_mul(a, b):
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def optimal_reserve(n, seller_value):
    v0 = _q(seller_value)
    # seller payoff as polynomial coefficients in r: revenue(r) + v0 r^n; build revenue by sampling and solving is
    # avoided: expand the tail-sum expression directly.
    #   r (1 - r^n) + (1 - r) - (1 - r^(n+1))/(n+1) - n[(1 - r^n)/n - (1 - r^(n+1))/(n+1)] + v0 r^n
    c = [Fr(0)] * (n + 2)
    c[1] += 1; c[n + 1] -= 1                    # r - r^(n+1)
    c[0] += 1; c[1] -= 1                        # 1 - r
    c[0] -= Fr(1, n + 1); c[n + 1] += Fr(1, n + 1)
    c[0] -= 1; c[n] += 1                        # -(1 - r^n)
    c[0] += Fr(n, n + 1); c[n + 1] -= Fr(n, n + 1)
    c[n] += v0
    d = [k * c[k] for k in range(1, len(c))]    # derivative coefficients
    dp = lambda r: sum(a * r ** k for k, a in enumerate(d))
    lo, hi = Fr(0), Fr(1)
    if dp(hi) >= 0:
        return 1.0
    # the derivative is >= 0 near 0 for these payoffs; locate the sign change
    for _ in range(60):
        m = (lo + hi) / 2
        if dp(m) > 0:
            lo = m
        else:
            hi = m
        lo, hi = Fr(lo).limit_denominator(10 ** 30), Fr(hi).limit_denominator(10 ** 30)
    return float((lo + hi) / 2)
