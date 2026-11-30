"""Best single trade.

One trade: the best sale at time j pairs with the cheapest price before j. Sweep left to right carrying the
lowest price so far; the answer is the largest (price - lowest so far). The days version carries the index of
that low instead (its first occurrence) and replaces the best trade only on a strict improvement, which yields
the earliest sell and, for that sell, the earliest buy.

Two trades: a four-state machine, each state being the most cash you can have after
    hold1 (bought once), done1 (sold once), hold2 (bought twice), done2 (sold twice).
Each price can move you one state along. Updating the states in reverse order uses the previous step's values;
a same-day sell and re-buy is harmless because it nets to nothing.

Time O(n), extra space O(1) for all three.
"""


def best_trade(prices):
    best = 0.0
    low = float("inf")
    for p in prices:
        if p < low:
            low = p
        elif p - low > best:
            best = p - low
    return best


def best_trade_days(prices):
    best, answer, low = 0, None, 0
    for j, p in enumerate(prices):
        if p < prices[low]:
            low = j
        elif p - prices[low] > best:
            best = p - prices[low]
            answer = [low, j]
    return answer


def best_two_trades(prices):
    ninf = float("-inf")
    hold1, done1, hold2, done2 = ninf, 0.0, ninf, 0.0
    for p in prices:
        done2 = max(done2, hold2 + p)
        hold2 = max(hold2, done1 - p)
        done1 = max(done1, hold1 + p)
        hold1 = max(hold1, -p)
    return done2
