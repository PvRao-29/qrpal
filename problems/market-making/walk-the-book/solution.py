"""Walking the book.

fill: take size level by level until the order is done or the book is empty; average = cost / filled.

slippage: side = +1 if the best level is above mid (we are buying), else -1.
    slippage_bps = side * (avg - mid) / mid * 1e4

max_qty_within: the worst acceptable average is target = mid * (1 + side * limit / 1e4). The average fill price
only gets worse as the order grows, so walk the levels keeping cost C and quantity Q. A level priced no worse
than the target can be taken whole. At a level priced worse than the target, x more units keep the average at
the target when
    (C + price * x) / (Q + x) = target    =>    x = (target * Q - C) / (price - target).
If x is less than the level's size the answer is Q + x; otherwise take the whole level and carry on.

Time O(number of levels), space O(1).
"""


def fill(levels, qty):
    cost = 0.0
    filled = 0
    for price, size in levels:
        if filled >= qty:
            break
        take = min(size, qty - filled)
        cost += price * take
        filled += take
    if filled <= 0:
        return [None, 0]
    return [cost / filled, filled]


def slippage_bps(levels, qty, mid):
    avg, filled = fill(levels, qty)
    if avg is None:
        return None
    side = 1 if levels[0][0] > mid else -1
    return side * (avg - mid) / mid * 1e4


def max_qty_within(levels, limit_bps, mid):
    if not levels:
        return 0.0
    side = 1 if levels[0][0] > mid else -1
    target = mid * (1 + side * limit_bps / 1e4)
    cost = 0.0
    filled = 0.0
    for price, size in levels:
        if side * (price - target) > 0:                     # this level drags the average past the target
            x = (target * filled - cost) / (price - target)
            if x < size:
                return filled + x
        cost += price * size
        filled += size
    return filled
