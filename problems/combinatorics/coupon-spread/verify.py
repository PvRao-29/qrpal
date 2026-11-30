"""Independent oracle for the coupon-collector spread.

- variance_draws: n <= 40, first-step analysis on the number collected in exact rationals: with T_j the remaining
  time from j collected, E T_j and E T_j^2 satisfy linear equations solved backwards from j = n. Up to n = 5000, the
  sum of the geometric variances (1 - p)/p^2 in exact rationals. Larger n skipped.
- prob_done_by / prob_done_at: exact integer inclusion-exclusion. The number of length-m sequences that use all n
  types is surj(m, n) = sum_j (-1)^j C(n, j) (n - j)^m, so P(T <= m) = surj(m, n) / n^m and
  P(T = m) = n surj(m - 1, n - 1) / n^m (choose the type that is missing until the last draw), divided exactly.
- variance_unequal: first-step analysis over the set S of types collected so far (2^r states), in 50-digit decimal
  arithmetic: E T_S = (1 + sum_{i not in S} p_i E T_{S+i}) / (1 - p_S), and the same for the second moment with
  E (1 + T')^2 = 1 + 2 E T' + E T'^2.
"""
import math
from decimal import Decimal, localcontext, Context
from fractions import Fraction


def variance_draws(n):
    if n <= 40:
        e, s = Fraction(0), Fraction(0)             # E T_n = 0, E T_n^2 = 0
        for j in range(n - 1, -1, -1):
            stay, move = Fraction(j, n), Fraction(n - j, n)
            # T_j = 1 + (T_j w.p. stay, T_{j+1} w.p. move): solve for the moments of T_j
            ej = (1 + move * e) / move
            sj = (1 + 2 * (stay * ej + move * e) + move * s) / move
            e, s = ej, sj
        return float(s - e * e)
    if n <= 5000:
        tot = Fraction(0)
        for k in range(1, n + 1):
            p = Fraction(k, n)
            tot += (1 - p) / (p * p)
        return float(tot)
    return None


def _surj(m, n):
    if n == 0:
        return 1 if m == 0 else 0
    return sum((-1) ** j * math.comb(n, j) * (n - j) ** m for j in range(n + 1))


def prob_done_by(n, m):
    return float(Fraction(_surj(m, n), n ** m))


def prob_done_at(n, m):
    if m < 1:
        return 0.0
    return float(Fraction(n * _surj(m - 1, n - 1), n ** m))


def variance_unequal(probs):
    r = len(probs)
    with localcontext(Context(prec=50)):
        P = [Decimal(x) for x in probs]
        full = (1 << r) - 1
        e = {full: Decimal(0)}
        s = {full: Decimal(0)}
        for S in range(full - 1, -1, -1):
            pin = sum((P[i] for i in range(r) if S >> i & 1), Decimal(0))
            move = 1 - pin
            ne = sum((P[i] * e[S | 1 << i] for i in range(r) if not S >> i & 1), Decimal(0))
            ns = sum((P[i] * s[S | 1 << i] for i in range(r) if not S >> i & 1), Decimal(0))
            eS = (1 + ne) / move
            sS = (1 + 2 * (pin * eS + ne) + ns) / move
            e[S], s[S] = eS, sS
        return float(s[0] - e[0] * e[0])


def covers(t):
    return t["call"] != "variance_draws" or t["args"][0] <= 5000
