"""Independent oracle for best-single-trade: brute force over every buy/sell pair (prices read as the decimals they
are written as), scanning sells and then buys in increasing order and keeping only strict improvements, so the first
maximum found is the earliest sell and then the earliest buy. Covers up to 3000 prices (150 for two trades)."""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _best(prices):
    P = [_q(p) for p in prices]
    best, where = F(0), None
    for j in range(len(P)):
        for i in range(j):
            if P[j] - P[i] > best:
                best, where = P[j] - P[i], [i, j]
    return best, where


def best_trade(prices):
    return float(_best(prices)[0])


def best_trade_days(prices):
    return _best(prices)[1]


def best_two_trades(prices):
    """Brute force over the split index k: the first trade within prices[0..k], the second within prices[k..]
    (the second buy may happen at the first sale's index), each by the brute-force single trade above."""
    n = len(prices)
    if n < 2:
        return 0.0
    return float(max(_best(prices[:k + 1])[0] + _best(prices[k:])[0] for k in range(n)))


def covers(t):
    return len(t["args"][0]) <= (150 if t["call"] == "best_two_trades" else 3000)
