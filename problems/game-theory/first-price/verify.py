"""Independent oracle for first-price: numerical integration (tanh-sinh quadrature, accurate to ~1e-14 even with
the endpoint singularities of v^(a-1)) of the defining expectations, with no closed forms.

- equilibrium_bid: E[max(Y, r) | Y < v], Y the highest of n - 1 rival values, from the density of Y:
  (r P(Y < r) + int_r^v y dP(Y <= y)) / P(Y < v).
- interim_utility: (v - bid) * P(win), with the oracle's bid.
- expected_revenue "second": the tail sum int_0^1 P(R > t) dt, where P(R > t) = P(max >= r) below the reserve and
  P(at least two values > t) above it.
- expected_revenue "first": n int_r^1 bid(v) P(Y < v) f(v) dv, with the oracle's own bid inside (a double integral).

check(): the reference's bid is a best reply. Against rivals using the reference's bid function, a bidder of value
v who bids beta (rivals' values below b^-1(beta)) gains nothing by moving beta away from b(v), on a grid of betas.
"""
import math
import random

_H = 1 / 32
_NODES = []
for _i in range(-int(4.2 / _H), int(4.2 / _H) + 1):
    _t = _i * _H
    _u = math.pi / 2 * math.sinh(_t)
    _w = _H * math.pi / 2 * math.cosh(_t) / math.cosh(_u) ** 2
    _NODES.append((1 / (1 + math.exp(-2 * _u)), _w / 2))   # (fraction of the way from a to b, weight / (b - a))


def _quad(f, a, b):
    if b <= a:
        return 0.0
    return (b - a) * math.fsum(w * f(a + (b - a) * s) for s, w in _NODES if 0 < s < 1)


def equilibrium_bid(v, n, a, reserve):
    r = reserve
    if v < r:
        return None
    if n == 1:
        return r
    if v == 0:
        return 0.0
    return _bid_times_pwin(v, n, a, r) / v ** (a * (n - 1))


def _bid_times_pwin(v, n, a, r):
    """E[max(Y, r); Y < v] = r P(Y < r) + int_r^v y dP(Y <= y), with P(Y <= y) = y^k."""
    k = a * (n - 1)
    return r * r ** k + _quad(lambda y: y * k * y ** (k - 1), r, v)


def interim_utility(v, n, a, reserve):
    if v < reserve:
        return 0.0
    return (v - equilibrium_bid(v, n, a, reserve)) * v ** (a * (n - 1))


def expected_revenue(n, a, reserve, auction):
    r = reserve
    F = lambda x: x ** a
    if auction == "second":
        low = r * (1 - F(r) ** n)
        high = _quad(lambda t: 1 - F(t) ** n - n * F(t) ** (n - 1) * (1 - F(t)), r, 1.0)
        return low + high
    return n * _quad(lambda v: _bid_times_pwin(v, n, a, r) * a * v ** (a - 1), r, 1.0)


def check(ref):
    rng = random.Random(21)
    fails = []
    for _ in range(25):
        n, a, r = rng.randint(2, 8), rng.choice([0.5, 1.0, 1.7, 3.0]), rng.choice([0.0, 0.0, 0.3, 0.55])
        v = rng.uniform(r, 1)
        bid = lambda x: ref["equilibrium_bid"](x, n, a, r)
        k = a * (n - 1)

        def utility(beta):                           # rivals bid b(value); P(all below beta) = z^k, z = b^-1(beta)
            if beta < r:
                return 0.0
            lo, hi = r, 1.0
            if beta >= bid(1.0):
                return v - beta
            for _ in range(80):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if bid(mid) < beta else (lo, mid)
            return (v - beta) * ((lo + hi) / 2) ** k

        u_star = utility(bid(v))
        for j in range(41):
            beta = r + (bid(1.0) - r) * j / 40
            if utility(beta) > u_star + 1e-12:
                fails.append(f"bidding {beta} beats the equilibrium bid {bid(v)} at v={v}, n={n}, a={a}, r={r}")
                break
    return fails
