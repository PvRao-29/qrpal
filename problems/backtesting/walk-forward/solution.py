"""Walk-forward splits and purged k-fold with an embargo.

Walk-forward: test block j is [train + j * test, train + (j + 1) * test) and exists while its end is <= n. The
training window ends where the test block starts and begins `train` earlier (rolling) or at 0 (anchored).

Purged k-fold: label windows are the closed intervals [i, i + h]. For a test block [a, b) the union of the test
windows is [a, b - 1 + h]. A training observation i overlaps it iff i <= b - 1 + h and i + h >= a, that is
a - h <= i <= b - 1 + h. Outside the block this is

    left purge   [a - h, a)        right purge   [b, b + h)        embargo   [b + h, b + h + e)

so the training set is { i < a - h } union { i >= b + h + e }, clipped to 0..n-1.

Time O(n / test) for walk_forward and O(k * n) for purged_kfold (the size of the output).
"""


def walk_forward(n, train, test, anchored):
    out = []
    start = train
    while start + test <= n:
        out.append([0 if anchored else start - train, start, start, start + test])
        start += test
    return out


def purged_kfold(n, k, horizon, embargo):
    base, extra = divmod(n, k)
    out = []
    a = 0
    for f in range(k):
        b = a + base + (1 if f < extra else 0)
        left_end = max(0, a - horizon)                  # train on [0, left_end)
        right_start = min(n, b + horizon + embargo)     # and on [right_start, n)
        out.append([a, b, list(range(0, left_end)) + list(range(right_start, n))])
        a = b
    return out
