"""Independent oracle for rolling-min: the minimum of every window recomputed from scratch (the quadratic method the
problem forbids), and for the time window a backward scan from each tick. Covers n * window <= 3e6."""


def rolling_min(xs, window):
    return [min(xs[i:i + window]) for i in range(len(xs) - window + 1)]


def rolling_min_time(times, prices, horizon):
    out = []
    for i in range(len(times)):
        j, best = i, prices[i]
        while j >= 0 and times[j] > times[i] - horizon:
            best = min(best, prices[j])
            j -= 1
        out.append(best)
    return out


def covers(t):
    a = t["args"]
    if t["call"] == "rolling_min":
        return len(a[0]) * max(1, min(a[1], len(a[0]))) <= 3_000_000
    return len(a[0]) <= 3000
