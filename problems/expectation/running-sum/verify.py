"""Independent oracle for running-sum: forward over rolls instead of backward over targets.

Track the distribution of the running total after k rolls (only the part still below the target matters).
- E[rolls to reach n] = sum_{k >= 0} P(N > k) = sum_k P(S_k < n);
- P(the total ever equals x) = sum_k P(S_k = x)  (the total strictly increases, so these events are disjoint).
50-digit decimals; covers targets up to 300.
"""
from decimal import Decimal as D, localcontext


def _forward(limit, s):
    """Yields, for k = 0, 1, ..., the list dist[t] = P(S_k = t) for t < limit + 1, until no mass is left below."""
    dist = [D(0)] * (limit + 1)
    dist[0] = D(1)
    while True:
        yield dist
        nxt = [D(0)] * (limit + 1)
        live = False
        for t, p in enumerate(dist):
            if p and t < limit:
                share = p / s
                for j in range(1, s + 1):
                    if t + j <= limit:
                        nxt[t + j] += share
                live = True
        if not live:
            return
        dist = nxt


def expected_rolls_to_reach(n, sides):
    with localcontext() as c:
        c.prec = 50
        return float(sum(sum(d[:n]) for d in _forward(n, sides)))


def prob_sum_hits(x, sides):
    with localcontext() as c:
        c.prec = 50
        return float(sum(d[x] for d in _forward(x, sides)))


def covers(t):
    return t["args"][0] <= 300
