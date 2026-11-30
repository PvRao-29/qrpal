"""A limit order's race against the other side of the book.

You need a = ahead + 1 bid events (the shares in front of you, then your own) before b = opposite ask events.
State (i, j) = bid events still needed, ask events still needed. One event moves to (i - 1, j) with probability
p and to (i, j - 1) otherwise, so with P(0, j) = 1 and P(i, 0) = 0

    P(i, j) = p P(i - 1, j) + (1 - p) P(i, j - 1)          fill probability
    E(i, j) = 1 + p E(i - 1, j) + (1 - p) E(i, j - 1)      expected events, E(0, j) = E(i, 0) = 0

Closed forms (the race is decided within a + b - 1 events; play them all):

    P = P(Binomial(a + b - 1, p) >= a) = sum_{k=0}^{b-1} C(a - 1 + k, k) p^a (1 - p)^k
    E = (a / p) P(Binomial(a + b, p) >= a + 1) + (b / (1 - p)) P(Binomial(a + b, p) <= a - 1)

The tables are filled row by row and only one row is kept: time O(a b), space O(b).
"""


def _race(ahead, opposite, p, base, step):
    """Fill the table for V(i, j) = step + p V(i-1, j) + (1-p) V(i, j-1) with V(0, j) = base and V(i, 0) = 0."""
    a, b = ahead + 1, opposite
    row = [0.0] + [base] * b              # i = 0
    for _ in range(a):
        new = [0.0] * (b + 1)
        for j in range(1, b + 1):
            new[j] = step + p * row[j] + (1 - p) * new[j - 1]
        row = new
    return row[b]


def fill_probability(ahead, opposite, p):
    return _race(ahead, opposite, p, 1.0, 0.0)


def expected_events(ahead, opposite, p):
    return _race(ahead, opposite, p, 0.0, 1.0)
