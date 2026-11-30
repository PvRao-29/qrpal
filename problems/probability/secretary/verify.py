"""Independent oracle for the secretary problem.

- success_prob: for n <= 8, play the rule on all n! orders and count wins (exact). For larger n, use Renyi's
  theorem that the events "candidate j is a record" (better than all before) are independent with probability
  1/j: the rule wins at i exactly when there is no record among r..i-1, a record at i, and no record after i.
  Exact fractions, no harmonic-sum formula.
- best_cutoff: scan every r with that formula (floats via fsum; the statement guarantees no knife edge), for
  n <= 2000.
- stopping game: backward induction in 50-digit decimals. With V the value of continuing, a draw u is worth
  max(u, V); E[max(U, V)] is integrated piecewise (the integrand is linear on [0, V] and on [V, 1], so the
  trapezoid rule on each piece is exact). The threshold at each position is found by bisection on the derivative
  of the expected payoff of "keep iff u >= tau", i.e. where keeping and continuing are worth the same.
"""
import math
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import permutations


def _brute(n, r):
    wins = 0
    for order in permutations(range(n)):        # larger number = better candidate
        best_seen = -1
        for i, c in enumerate(order, start=1):
            if i >= r and c > best_seen:
                wins += c == n - 1
                break
            best_seen = max(best_seen, c)
    return F(wins, math.factorial(n))


def _records(n, r, exact=True):
    one = F(1) if exact else 1.0
    if r == 1:
        return one / n
    total = 0 * one
    none_before = one                            # P(no record in r .. i-1)
    after = [one] * (n + 2)                      # after[i] = P(no record in i+1 .. n)
    for j in range(n, 0, -1):
        after[j - 1] = after[j] * (1 - one / j)
    for i in range(r, n + 1):
        total += none_before * (one / i) * after[i]
        none_before *= 1 - one / i
    return total


def success_prob(n, r):
    return float(_brute(n, r) if n <= 8 else _records(n, r))


def best_cutoff(n):
    vals = [(r, _records(n, r, exact=False)) for r in range(1, n + 1)]
    best = max(v for _, v in vals)
    r = next(r for r, v in vals if v >= best - 1e-15)
    return [r, float(_records(n, r))]


def _value(v):
    """E[max(U, v)] for U uniform: integrate the two linear pieces exactly."""
    return v * v + (1 - v) * (v + 1) / 2         # [0, v] contributes v * v; [v, 1] is a trapezoid


def stopping_value(n):
    with localcontext() as c:
        c.prec = 50
        v = D(0)                                 # with nothing left after this draw you must keep it: E[U] = 1/2
        for _ in range(n):
            v = _value(v)
        return float(v)


def thresholds(n):
    with localcontext() as c:
        c.prec = 50
        cont, out = [], D(0)
        vals = [D(0)]
        for _ in range(n - 1):
            vals.append(_value(vals[-1]))
        for k in range(n - 1, -1, -1):           # k draws still to come after this one
            V = vals[k]
            lo, hi = D(0), D(1)                  # payoff(tau) = (1 - tau^2)/2 + tau V; derivative V - tau
            for _ in range(200):
                mid = (lo + hi) / 2
                if V - mid > 0:
                    lo = mid
                else:
                    hi = mid
            cont.append(float((lo + hi) / 2) if k else 0.0)
        return cont


def covers(t):
    if t["call"] in ("success_prob", "best_cutoff"):
        return t["args"][0] <= 2000
    return True
