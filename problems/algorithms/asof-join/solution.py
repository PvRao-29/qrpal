"""As-of join with two pointers.

Both time lists are sorted, so as the trades advance, the "latest quote at or before the trade" can only move
forward. Keep one pointer j into the quotes and, for each trade, advance it while the NEXT quote is still at or
before the trade time. The pointer never moves back, so the total work is one pass over each list.

With a tolerance, the matched quote is the same one; it is simply rejected if it is too old. (You must not go
looking for a different quote: an older one is older still, and a newer one is in the future.)

Time O(n + m), extra space O(1) beyond the output.
"""


def asof_join(trade_times, quote_times, quote_values):
    out = []
    j, m = -1, len(quote_times)
    for t in trade_times:
        while j + 1 < m and quote_times[j + 1] <= t:
            j += 1
        out.append(quote_values[j] if j >= 0 else None)
    return out


def asof_join_tolerance(trade_times, quote_times, quote_values, max_age):
    out = []
    j, m = -1, len(quote_times)
    for t in trade_times:
        while j + 1 < m and quote_times[j + 1] <= t:
            j += 1
        out.append(quote_values[j] if j >= 0 and t - quote_times[j] <= max_age else None)
    return out
