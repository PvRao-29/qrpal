"""The best split of one feature: the building block of a regression tree.

For any group of n numbers with sum S, the squared error about the group's own mean is

    sum (y_i - ybar)^2 = sum y_i^2 - S^2 / n.

So for a split into left and right, SSE = sum y_i^2 - (S_L^2 / n_L + S_R^2 / n_R). The first term does not
depend on the split: minimising SSE is the same as maximising

    score = S_L^2 / n_L + S_R^2 / n_R.

Sort the rows by x once. Sweeping the sorted rows left to right, S_L is a running sum, S_R = S - S_L, and each
candidate is scored in O(1). A candidate exists only between two different x values, so positions where the
next x is equal are skipped. Keeping the first strict improvement implements "ties to the smallest threshold".
Scores are compared as fractions (cross-multiplied), so with integer targets an exact tie stays exact.

The reported SSE is recomputed directly from the two sides (one more O(n) pass): the shortcut formula
subtracts two large, nearly equal numbers when the split is good, which costs digits.

Gain = SSE before - SSE after = n_L n_R / n * (ybar_L - ybar_R)^2 >= 0.

Time O(n log n) for the sort plus O(n) for the sweep; space O(n).
"""


def _sse(values):
    if not values:
        return 0.0
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values)


def best_split(x: list, y: list):
    n = len(x)
    order = sorted(range(n), key=lambda i: x[i])
    xs = [x[i] for i in order]
    ys = [y[i] for i in order]
    if n < 2 or xs[0] == xs[-1]:
        return None
    total = sum(ys)
    left = 0
    best_i, best_num, best_den = -1, 0, 1
    for i in range(n - 1):
        left += ys[i]
        if xs[i] == xs[i + 1]:
            continue                                   # not a boundary between distinct values
        n_left, n_right, right = i + 1, n - i - 1, total - left
        num = left * left * n_right + right * right * n_left         # score = num / den
        den = n_left * n_right
        # compare num / den with the best so far by cross-multiplying: no division, so integer targets are
        # compared exactly. Strict '>' keeps the earliest (smallest) threshold on a tie.
        if best_i < 0 or num * best_den > best_num * den:
            best_i, best_num, best_den = i, num, den
    threshold = (xs[best_i] + xs[best_i + 1]) / 2
    return [threshold, _sse(ys[:best_i + 1]) + _sse(ys[best_i + 1:])]


def split_gain(x: list, y: list) -> float:
    best = best_split(x, y)
    if best is None:
        return 0.0
    return _sse(y) - best[1]
