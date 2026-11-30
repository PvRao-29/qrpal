"""Independent oracle for sum-divisible: run the game forward instead of solving equations.

Carry the distribution of the running sum's residue over the paths that have not stopped yet, one roll at a time;
mass landing on residue 0 stops. E[rolls] = sum_k P(N > k), accumulated until the live mass is below 1e-38.
40-digit decimals. No linear system, and no "the answer is n" insight.
"""
from decimal import Decimal as D, localcontext


def _expected(n, sides, start):
    with localcontext() as c:
        c.prec = 40
        live = [D(0)] * n
        live[start % n] = D(1)
        total, first = D(0), True
        face = D(1) / sides
        while True:
            mass = sum(live)
            if mass < D("1e-38"):
                break
            total += mass                          # P(N > k)
            nxt = [D(0)] * n
            for r, p in enumerate(live):
                if p:
                    share = p * face
                    for f in range(1, sides + 1):
                        nxt[(r + f) % n] += share
            nxt[0] = D(0)                          # stopped at a multiple of n
            live = nxt
        return float(total)


def expected_rolls_until_divisible(n, sides):
    return _expected(n, sides, 0)


def expected_from_residue(n, sides, r):
    return _expected(n, sides, r)
