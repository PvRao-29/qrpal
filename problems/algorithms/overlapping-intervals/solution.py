"""Merging intervals and counting concurrency.

Merge: sort by start. Sweep once, keeping the block being built. The next interval either starts at or before
the block's end (it overlaps or touches: extend the end if it reaches further) or starts after it (the block is
finished: start a new one). Sorting by start is what makes "compare with the last block only" sufficient.

Max overlap (sweep line): turn every interval into two events, +1 at its start and -1 at its end, sort them by
time and keep a running count. The intervals are closed, so at equal times the starts must be processed before
the ends: [1, 4] and [4, 6] are both open at time 4.

Both: time O(n log n) for the sort, O(n) extra space.
"""


def merge_intervals(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            if end > out[-1][1]:
                out[-1][1] = end
        else:
            out.append([start, end])
    return out


def max_overlap(intervals):
    events = []
    for start, end in intervals:
        events.append((start, 0))               # 0 sorts before 1: starts first at equal times
        events.append((end, 1))
    events.sort()
    best = current = 0
    for _, kind in events:
        if kind == 0:
            current += 1
            if current > best:
                best = current
        else:
            current -= 1
    return best
