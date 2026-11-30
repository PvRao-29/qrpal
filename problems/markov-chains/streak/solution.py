"""Waiting for a streak.

Let E_k be the expected trials to reach a streak of k. To get there you first reach a streak of k - 1
(E_{k-1} trials), then make one more trial: with probability p you are done, otherwise you start over.

    E_k = E_{k-1} + 1 + (1 - p) * E_k    =>    E_k = (E_{k-1} + 1) / p,   E_0 = 0

which unrolls to E_k = sum_{j=1..k} p^-j = (1 - p^k) / ((1 - p) p^k).

Any face: after the first roll, each later roll extends the current run with probability 1/n and otherwise
restarts it at length 1 (not 0). That is the same recursion one level down: 1 + E_{k-1}(p = 1/n).

Time O(k), space O(1).
"""


def expected_trials(p: float, k: int) -> float:
    e = 0.0
    for _ in range(k):
        e = (e + 1.0) / p
    return e


def expected_rolls_any_face(n: int, k: int) -> float:
    return 1.0 + expected_trials(1.0 / n, k - 1)
