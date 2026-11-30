"""Runs of successes.

Let P[m] be the probability that the first m trials contain a run of at least r successes, and split the
event by WHEN the first such run is completed. It is completed exactly at trial m (m > r) when

    - trials m-r+1 .. m are all successes                      (probability p^r),
    - trial m-r is a failure, or the run would have been completed earlier   (probability 1 - p),
    - there is no run of r among the first m-r-1 trials        (probability 1 - P[m-r-1]),

and these three involve disjoint sets of trials, so they are independent. With P[m] = 0 for m < r and
P[r] = p^r,

    P[m] = P[m-1] + (1 - P[m-r-1]) * (1 - p) * p^r.

Every term added is non-negative, so nothing cancels: a probability of 1e-40 comes out with full relative
accuracy. (Computing P(no run) and subtracting it from 1 would return 0.0 there.)

The longest run L satisfies {L >= r} = {there is a run of at least r}, so by the tail-sum formula

    E[L] = sum_{r=1..n} P(L >= r) = sum_{r=1..n} prob_run(n, r, p).

Time O(n) for prob_run and O(n^2) for expected_longest_run; space O(n).
"""


def prob_run(n: int, r: int, p: float) -> float:
    if r > n or p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    block = (1.0 - p) * p ** r            # a failure followed by r successes
    done = [0.0] * (n + 1)                # done[m] = P(a run of r somewhere in the first m trials)
    done[r] = p ** r
    for m in range(r + 1, n + 1):
        done[m] = done[m - 1] + (1.0 - done[m - r - 1]) * block
    return done[n]


def expected_longest_run(n: int, p: float) -> float:
    return sum(prob_run(n, r, p) for r in range(1, n + 1))
