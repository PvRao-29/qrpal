"""Independent oracle for the birthday problems: counting, not logarithms.

- P(no shared birthday among n) = (number of injective assignments) / (all assignments) = d (d-1) ... (d-n+1) / d^n,
  exact integers; the searches scan n upward with that exact ratio (q = 1: the pigeonhole answer d + 1);
- birthmate: 1 - (1 - 1/d)^n in 50-digit decimal arithmetic, and a scan upward for the smallest n (q = 1: None,
  since (1 - 1/d)^n is never 0).
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _no_match(n, d):
    if n > d:
        return F(0)
    num = 1
    for i in range(n):
        num *= d - i
    return F(num, d ** n)


def prob_shared(n, d):
    return float(1 - _no_match(n, d))


def min_people(d, q):
    if q >= 1:
        return d + 1
    q = F(q)
    n, no_match = 1, F(1)
    while 1 - no_match < q:
        no_match *= F(d - n, d)
        n += 1
    return n


def prob_birthmate(n, d):
    with localcontext() as c:
        c.prec = 50
        return float(1 - (1 - D(1) / d) ** n)


def min_people_birthmate(d, q):
    if q >= 1:
        return None
    with localcontext() as c:
        c.prec = 50
        q, keep, stay, n = D(repr(q)), 1 - D(1) / d, D(1), 0
        while 1 - stay < q:
            stay *= keep
            n += 1
        return n
