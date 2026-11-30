"""Independent oracle for drop-dead.

For n live dice, the distribution of how many survive a throw is built by convolving one die at a time (alive with
probability q = #live faces / sides), not from binomial coefficients. A clean throw (all survive) scores the sum of
n live faces, which averages n times the mean live face. Then, instead of solving the equation that refers to
itself, E_n is found by value iteration,
    x <- P(clean) (n a + x) + sum_{j < n} P(j survive) E_j,
in 60-digit decimals until the change is below 1e-45.
"""
from decimal import Decimal as D, localcontext


def expected_score_general(dice, sides, dead):
    live = [f for f in range(1, sides + 1) if f not in set(dead)]
    if not live:
        return 0.0
    with localcontext() as c:
        c.prec = 60
        q = D(len(live)) / sides
        a = D(sum(live)) / len(live)
        E = [D(0)]
        for n in range(1, dice + 1):
            dist = [D(1)]                         # dist[j] = P(j of the dice so far survive)
            for _ in range(n):
                nxt = [D(0)] * (len(dist) + 1)
                for j, p in enumerate(dist):
                    nxt[j] += p * (1 - q)
                    nxt[j + 1] += p * q
                dist = nxt
            clean = dist[n]
            rest = sum(dist[j] * E[j] for j in range(n))
            x = D(0)
            for _ in range(100000):
                nx = clean * (n * a + x) + rest
                if abs(nx - x) < D("1e-45"):
                    x = nx
                    break
                x = nx
            E.append(x)
        return float(E[dice])


def expected_score(dice):
    return expected_score_general(dice, 6, [2, 5])
