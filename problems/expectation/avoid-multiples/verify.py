"""Independent oracle for avoid-multiples: test the cut-off instead of trusting it.

Backward induction from a horizon far beyond the reference's (120 blocks of m, assuming only "stop" at the
horizon itself), in 60-digit decimals:  v(n) = 0 at positive multiples of m, otherwise max(n, mean of v(n + 1..n + 6)).
The value is computed with two horizons (90 and 120 blocks) and must agree, which checks that the horizon no longer
matters. For a total beyond the table, the position is decided by a local backward induction over the 60 blocks
above it (no use of the "a multiple within reach" rule).
"""
from decimal import Decimal as D, localcontext


def _table(m, start, blocks):
    top = (start // m + blocks) * m
    v = {}
    for n in range(top + 6, start - 1, -1):
        if n > 0 and n % m == 0:
            v[n] = D(0)
        elif n >= top - 6:
            v[n] = D(n)
        else:
            v[n] = max(D(n), sum(v[n + j] for j in range(1, 7)) / 6)
    return v


def game_value(m):
    with localcontext() as c:
        c.prec = 60
        a = sum(_table(m, 0, 90)[j] for j in range(1, 7)) / 6
        b = sum(_table(m, 0, 120)[j] for j in range(1, 7)) / 6
        assert abs(a - b) < D("1e-30") * b, "the horizon still moves the value"
        return float(b)


def should_stop(m, total):
    with localcontext() as c:
        c.prec = 60
        v = _table(m, total, 60)
        roll = sum(v[total + j] for j in range(1, 7)) / 6
        return D(total) >= roll
