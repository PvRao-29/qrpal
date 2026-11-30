"""Lagrange multipliers: two allocation problems with closed forms.

Log utility. L = sum a_i ln x_i - lam (sum p_i x_i - B). Setting dL/dx_i = 0 gives a_i / x_i = lam p_i, so the
money spent on coordinate i is p_i x_i = a_i / lam. Summing over i and using the budget: lam = sum(a) / B. Hence

    x_i = (a_i / sum(a)) * B / p_i          (spend the fraction a_i / sum(a) of the budget on coordinate i)
    lam = sum(a) / B                        (the shadow price: d(optimal value) / dB)

Minimum variance. L = sum s_i^2 w_i^2 - lam (sum w_i - 1) gives 2 s_i^2 w_i = lam, so w_i is proportional to
1 / s_i^2, normalised to sum to 1.

Both objectives are concave / convex, so the stationary point is the optimum. Time O(n), space O(n).
"""


def log_allocation(a: list, p: list, budget: float) -> list:
    total = sum(a)
    return [ai / total * budget / pi for ai, pi in zip(a, p)]


def min_variance_weights(sds: list) -> list:
    inv = [1.0 / (s * s) for s in sds]
    total = sum(inv)
    return [v / total for v in inv]


def shadow_price(a: list, p: list, budget: float) -> float:
    return sum(a) / budget
