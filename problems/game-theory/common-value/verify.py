"""Independent oracle for common-value: the expected profit integrated in the other order, numerically.

For each value y of the best rival signal Y (density (n-1) y^(n-2)), bidder 1 wins when their signal x exceeds
phi(y) = (alpha_o y + gamma_o - gamma_m) / alpha_m; the profit given (x, Y = y) has mean x/n + y/2 - price. The inner
integral over x is done by hand (a linear function), the outer one over y by tanh-sinh quadrature split at the kinks
of phi. The bid functions are built from their definitions: naive = E[V | s] and equilibrium = E[V | s, Y = s],
with E[V | s, Y = y] computed from the conditional law of the remaining n - 2 signals (uniform below y).

check(): the equilibrium bid is a best reply. For a signal x against rivals using it, the expected profit of a bid
beta, by quadrature over Y, is maximal at beta = b(x) over a grid of deviations.
"""
import math
import random

_H = 1 / 32
_NODES = []
for _i in range(-int(4.2 / _H), int(4.2 / _H) + 1):
    _t = _i * _H
    _u = math.pi / 2 * math.sinh(_t)
    _NODES.append((1 / (1 + math.exp(-2 * _u)), _H * math.pi / 2 * math.cosh(_t) / math.cosh(_u) ** 2 / 2))


def _quad(f, a, b):
    if b <= a:
        return 0.0
    return (b - a) * math.fsum(w * f(a + (b - a) * s) for s, w in _NODES if 0 < s < 1)


def _cond_value(x, y, n):
    """E[V | own signal x, best rival y]: the other n - 2 rivals are uniform on [0, y]."""
    return (x + y + (n - 2) * (y / 2)) / n


def _bid(strategy, n):
    if strategy == "naive":                              # E[V | x] = (x + (n - 1) * 1/2) / n
        return lambda x: (x + (n - 1) * 0.5) / n
    return lambda x: _cond_value(x, x, n)


def equilibrium_bid(s, n):
    return _bid("equilibrium", n)(s)


def expected_profit(n, mine, others):
    bm, bo = _bid(mine, n), _bid(others, n)
    am, gm = bm(1.0) - bm(0.0), bm(0.0)
    ao, go = bo(1.0) - bo(0.0), bo(0.0)
    phi = lambda y: (ao * y + go - gm) / am

    def inner(y):                                        # int over x in (phi(y), 1] of (x/n + y/2 - b_o(y)) dx
        lo = min(max(phi(y), 0.0), 1.0)
        return ((1 - lo * lo) / 2) / n + (1 - lo) * (y / 2 - bo(y))

    cuts = sorted({0.0, 1.0} | {c for c in ((gm - go) / ao, (am + gm - go) / ao) if 0 < c < 1})
    dens = lambda y: (n - 1) * y ** (n - 2)
    return math.fsum(_quad(lambda y: inner(y) * dens(y), a, b) for a, b in zip(cuts, cuts[1:]))


def check(ref):
    rng = random.Random(8)
    fails = []
    for _ in range(20):
        n, x = rng.randint(2, 12), rng.random()
        b = lambda s: ref["equilibrium_bid"](s, n)

        def profit(beta):                                # rivals bid b(Y): win iff b(Y) < beta
            top = min(1.0, beta / b(1.0)) if b(1.0) > 0 else 1.0
            return _quad(lambda y: (x / n + y / 2 - b(y)) * (n - 1) * y ** (n - 2), 0.0, max(top, 0.0))

        best = profit(b(x))
        for j in range(31):
            beta = b(1.0) * j / 30
            if profit(beta) > best + 1e-12:
                fails.append(f"n={n}, signal {x}: bidding {beta} beats the equilibrium bid {b(x)}")
                break
    return fails
