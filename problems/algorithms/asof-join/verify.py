"""Independent oracle for asof-join: for every trade, scan all the quotes and keep the latest one at or before it
(the O(nm) method the problem forbids). Covers n * m <= 4e6."""


def _prevailing(t, qt):
    best = None
    for i, q in enumerate(qt):
        if q <= t:
            best = i
    return best


def asof_join(trade_times, quote_times, quote_values):
    out = []
    for t in trade_times:
        i = _prevailing(t, quote_times)
        out.append(None if i is None else quote_values[i])
    return out


def asof_join_tolerance(trade_times, quote_times, quote_values, max_age):
    out = []
    for t in trade_times:
        i = _prevailing(t, quote_times)
        out.append(None if i is None or t - quote_times[i] > max_age else quote_values[i])
    return out


def covers(t):
    return len(t["args"][0]) * max(1, len(t["args"][1])) <= 4_000_000
