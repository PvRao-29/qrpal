"""Independent oracle for overlapping-intervals, by brute force (covers up to 2000 intervals):
- merge: union-find over every pair of intervals that share a point, then each group's min start and max end;
- peak concurrency: the maximum always occurs at some interval's start, so count, for every start, how many
  intervals contain it."""


def merge_intervals(intervals):
    n = len(intervals)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(n):
        for j in range(i + 1, n):
            (a, b), (c, d) = intervals[i], intervals[j]
            if max(a, c) <= min(b, d):
                parent[find(i)] = find(j)
    groups = {}
    for i, (a, b) in enumerate(intervals):
        r = find(i)
        lo, hi = groups.get(r, (a, b))
        groups[r] = (min(lo, a), max(hi, b))
    return sorted([list(g) for g in groups.values()])


def max_overlap(intervals):
    return max((sum(1 for a, b in intervals if a <= s <= b) for s, _ in intervals), default=0)


def covers(t):
    return len(t["args"][0]) <= 2000
