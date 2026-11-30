"""Ticket line and the ballot problem (reflection principle).

Ticket line. Write +1 for a $5 customer and -1 for a $10 customer. The cashier's stock of $5 bills is the
running sum, and the queue stalls exactly when the sum first hits -1. All C(n+m, m) orders are equally
likely. Take a bad order and flip every step after the first visit to -1: the path now ends at
-2 - (n - m) instead of n - m, i.e. it has n + 1 steps of -1 and m - 1 steps of +1. The flip is a bijection
between bad orders and all such paths, so

    P(stall) = C(n+m, m-1) / C(n+m, m) = m / (n + 1),       P(no stall) = (n + 1 - m) / (n + 1)   (m <= n)

and 0 when m > n.

Ballot. A must take the first ballot, probability a / (a + b). After that A leads by 1, and the remaining
a - 1 ballots for A and b for B must never bring the lead back to 0. That is a ticket line with n = a - 1 and
m = b, probability (a - b) / a. Multiplying,

    P(A strictly ahead throughout) = (a - b) / (a + b).

Time O(1), space O(1).
"""


def prob_no_stall(n: int, m: int) -> float:
    if m > n:
        return 0.0
    return (n - m + 1) / (n + 1)


def prob_always_ahead(a: int, b: int) -> float:
    if b >= a:
        return 0.0
    return (a - b) / (a + b)
