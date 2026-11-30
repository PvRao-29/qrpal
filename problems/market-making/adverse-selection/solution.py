"""Quoting against informed flow (one-period Glosten-Milgrom).

Let p = P(high) and mu = P(informed). An informed trader buys exactly when the value is high; a noise trader
buys half the time. So
    P(buy | high) = mu + (1 - mu) / 2 = (1 + mu) / 2,      P(buy | low) = (1 - mu) / 2
and by Bayes
    P(high | buy)  = p (1 + mu) / (p (1 + mu) + (1 - p) (1 - mu))
    P(high | sell) = p (1 - mu) / (p (1 - mu) + (1 - p) (1 + mu)).
The zero-profit quotes are the conditional expectations: ask = E[V | buy], bid = E[V | sell].

A sequence of trades is the same update applied repeatedly: each buy multiplies the odds of "high" by
(1 + mu) / (1 - mu) and each sell divides them by it, so only (#buys - #sells) matters.

Time O(1) for quotes, O(len(trades)) for the belief.
"""


def _update(p, informed, direction):
    """Posterior P(high) after one trade; direction is +1 for a buy, -1 for a sell."""
    like_high = (1 + direction * informed) / 2
    like_low = (1 - direction * informed) / 2
    return p * like_high / (p * like_high + (1 - p) * like_low)


def quotes(v_low, v_high, p_high, informed):
    bid = v_low + (v_high - v_low) * _update(p_high, informed, -1)
    ask = v_low + (v_high - v_low) * _update(p_high, informed, +1)
    return [bid, ask]


def belief_after(p_high, informed, trades):
    p = p_high
    for t in trades:
        p = _update(p, informed, 1 if t == "B" else -1)
    return p
