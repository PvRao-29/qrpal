"""Independent oracle for longest-run.

- prob_run: a Markov chain on the current run length (0 .. r-1) with an absorbing "run found" state, stepped n
  times in 60-digit decimals. The answer is the absorbed mass, accumulated by additions of non-negative terms
  only, so a tiny answer keeps its relative accuracy. This is the n x r method the statement rules out for speed,
  so it covers n * r <= 400000.
- expected_longest_run: for n <= 16, enumerate all 2^n sequences with their exact probabilities and average the
  longest run; for larger n (up to 120), sum the chain's tail probabilities P(L >= r) over r.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _chain(n, r, p):
    if r > n:
        return D(0)
    p = D(repr(p)) if isinstance(p, float) else D(p)
    q = 1 - p
    state = [D(0)] * r
    state[0] = D(1)
    found = D(0)
    for _ in range(n):
        new = [D(0)] * r
        new[0] = sum(state) * q
        for k in range(r - 1):
            new[k + 1] = state[k] * p
        found += state[r - 1] * p
        state = new
    return found


def prob_run(n, r, p):
    with localcontext() as c:
        c.prec = 60
        return float(_chain(n, r, p))


def expected_longest_run(n, p):
    if n <= 16:
        P, total = F(p), F(0)
        for mask in range(1 << n):
            best = run = 0
            w = F(1)
            for i in range(n):
                if mask >> i & 1:
                    run += 1
                    best = max(best, run)
                    w *= P
                else:
                    run = 0
                    w *= 1 - P
            total += w * best
        return float(total)
    with localcontext() as c:
        c.prec = 40
        return float(sum(_chain(n, r, p) for r in range(1, n + 1)))


def covers(t):
    if t["call"] == "prob_run":
        n, r = t["args"][0], t["args"][1]
        return n * min(r, n) <= 400000
    return t["args"][0] <= 120
