"""Independent oracle for longest-stable-window: from every start, extend while the running range stays within the
limit (the quadratic method the problem forbids); a strictly longer run replaces the best, so ties keep the earliest
start. Covers n * (longest run) <= 4e6."""


def _best(prices, limit):
    best = None
    for i in range(len(prices)):
        lo = hi = prices[i]
        j = i
        while j + 1 < len(prices):
            lo2, hi2 = min(lo, prices[j + 1]), max(hi, prices[j + 1])
            if hi2 - lo2 > limit:
                break
            lo, hi, j = lo2, hi2, j + 1
        if best is None or j - i > best[1] - best[0]:
            best = [i, j]
    return best


def longest_stable(prices, limit):
    b = _best(prices, limit)
    return 0 if b is None else b[1] - b[0] + 1


def longest_stable_range(prices, limit):
    return _best(prices, limit)


def covers(t):
    return len(t["args"][0]) <= 3000
