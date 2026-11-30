"""Bidding against someone who knows the value.

V ~ U[lo, hi]; the owner sells iff bid >= V; the company is then worth m * V to us.
For lo <= b <= hi:
    P(accept) = (b - lo) / (hi - lo),    E[V | accept] = (lo + b) / 2
    profit(b) = (b - lo) (m (lo + b) / 2 - b) / (hi - lo)
Below lo the bid is never accepted (profit 0); above hi it always is (profit m (lo + hi) / 2 - b).

d/db of the numerator is (m - 2) b + lo:
    m <  2: concave, stationary point lo / (2 - m); clamp it to [lo, hi]  (it is below lo when m < 1)
    m >= 2: non-decreasing, so bid hi; except lo = 0 with m = 2, where the profit is identically 0 and the
            smallest optimal bid is lo.

Time O(1), space O(1).
"""


def expected_profit(lo, hi, multiplier, bid):
    if bid <= lo:
        return 0.0
    top = min(bid, hi)                       # the owner sells for values in [lo, top]
    p_accept = (top - lo) / (hi - lo)
    mean_v = (lo + top) / 2                  # E[V | accepted]
    return p_accept * (multiplier * mean_v - bid)


def optimal_bid(lo, hi, multiplier):
    if multiplier >= 2:
        return lo if (lo == 0 and multiplier == 2) else hi
    return min(hi, max(lo, lo / (2 - multiplier)))
