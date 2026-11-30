"""Gradient boosting with stumps, squared loss, one feature.

Why residuals. For L(F) = 1/2 sum_i (y_i - F(x_i))^2 the negative gradient with respect to the fitted value
F(x_i) is the residual r_i = y_i - F(x_i). A gradient step would add eta * r_i at each training point, but
that says nothing about new points. Boosting takes the step in a direction it can evaluate everywhere: the
stump closest to the residuals in least squares.

One round. With the rows sorted by x, the best stump comes from one sweep (see "The Best Split"): with S_L the
running sum of residuals and S_R = S - S_L, maximise S_L^2 / n_L + S_R^2 / n_R over the boundaries between
distinct x values, earliest boundary on ties. Its two values are the side means S_L / n_L and S_R / n_R, and
the update is r_i <- r_i - eta * (side mean).

What a round buys. Residuals always sum to zero, so the stump's gain is G = n_L mL^2 + n_R mR^2, and replacing
r by r - eta * m on each side lowers the sum of squares by exactly eta (2 - eta) G. The training MSE therefore
never rises for 0 < eta <= 1 (or any eta < 2).

Cost. Sorting once is O(n log n). Each round is O(n): the residuals are kept in sorted order, so nothing is
re-sorted and nothing is recomputed from scratch. Predicting replays the stored stumps: O(rounds) per point.

Time O(n log n + rounds * n + rounds * len(x_new)), space O(n + rounds).
"""


def _fit(x, y, rounds, learning_rate):
    """Returns (f0, stumps, mse_path); each stump is (threshold, left_value, right_value)."""
    n = len(x)
    order = sorted(range(n), key=lambda i: x[i])
    xs = [x[i] for i in order]
    f0 = sum(y) / n
    r = [y[i] - f0 for i in order]                     # residuals, kept in sorted-x order
    path = [sum(v * v for v in r) / n]
    stumps = []
    splittable = xs[0] != xs[-1]
    for _ in range(rounds):
        if not splittable:
            path.append(path[-1])
            continue
        total = sum(r)
        left = 0.0
        best_i, best_num, best_den, best_left = -1, 0.0, 1, 0.0
        for i in range(n - 1):
            left += r[i]
            if xs[i] == xs[i + 1]:
                continue                               # not a boundary between distinct values
            n_left, n_right, right = i + 1, n - i - 1, total - left
            num = left * left * n_right + right * right * n_left      # score = num / den
            den = n_left * n_right
            if best_i < 0 or num * best_den > best_num * den:          # strict: smallest threshold on ties
                best_i, best_num, best_den, best_left = i, num, den, left
        n_left = best_i + 1
        left_value = best_left / n_left
        right_value = (total - best_left) / (n - n_left)
        stumps.append(((xs[best_i] + xs[best_i + 1]) / 2, left_value, right_value))
        for i in range(n):
            r[i] -= learning_rate * (left_value if i <= best_i else right_value)
        path.append(sum(v * v for v in r) / n)
    return f0, stumps, path


def boost_predict(x: list, y: list, rounds: int, learning_rate: float, x_new: list) -> list:
    f0, stumps, _ = _fit(x, y, rounds, learning_rate)
    out = []
    for v in x_new:
        f = f0
        for threshold, left_value, right_value in stumps:
            f += learning_rate * (left_value if v < threshold else right_value)
        out.append(f)
    return out


def training_mse_path(x: list, y: list, rounds: int, learning_rate: float) -> list:
    return _fit(x, y, rounds, learning_rate)[2]
