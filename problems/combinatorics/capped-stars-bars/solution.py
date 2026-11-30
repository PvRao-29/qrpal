"""Stars and bars with caps: inclusion-exclusion over the variables that break their cap.

Without caps, x_1 + ... + x_r = t with x_i >= 0 has C(t + r - 1, r - 1) solutions. Let E_i be the event x_i > c.
On E_i, substitute x_i = y_i + c + 1: the count is the uncapped count for t - (c + 1). Any j of the events at once
remove j (c + 1). Inclusion-exclusion over the set of violated caps:

    N(t, r, c) = sum_{j >= 0} (-1)^j C(r, j) C(t - j (c + 1) + r - 1, r - 1),

summing while t - j (c + 1) >= 0. The terms alternate and are huge, so keep exact integers.

Dice: the sum of d dice with faces 1..s is d + (x_1 + ... + x_d) with 0 <= x_i <= s - 1, so
P(sum = t) = N(t - d, d, s - 1) / s^d, divided exactly before converting to a float.

Follow-up, individual bounds l_i <= x_i <= h_i: shift by the lows (t' = t - sum l_i, caps w_i = h_i - l_i), then
inclusion-exclusion over subsets S of violated caps, each removing sum_{i in S} (w_i + 1). Only the total removed
matters, so the subsets are first grouped by (size parity, removed amount) with a small dictionary DP, which
merges equal sums; worst case 2^r groups.

Time: O(min(r, t / (c + 1))) binomial coefficients of size O(r) for the uniform cap; O(2^r) groups for the
follow-up; space O(1) and O(2^r).
"""
import math
from fractions import Fraction


def _free(t, r):
    """Non-negative solutions of x_1 + ... + x_r = t."""
    if t < 0:
        return 0
    if r == 0:
        return 1 if t == 0 else 0
    return math.comb(t + r - 1, r - 1)


def count_capped(total, parts, cap):
    if parts == 0:
        return 1 if total == 0 else 0
    if total < 0 or total > parts * cap:
        return 0
    out, j = 0, 0
    while j <= parts and total - j * (cap + 1) >= 0:
        out += (-1) ** j * math.comb(parts, j) * _free(total - j * (cap + 1), parts)
        j += 1
    return out


def dice_sum_prob(dice, sides, total):
    return float(Fraction(count_capped(total - dice, dice, sides - 1), sides ** dice))


def count_bounded(total, lows, highs):
    r = len(lows)
    if any(h < l for l, h in zip(lows, highs)):
        return 0
    t = total - sum(lows)
    if t < 0:
        return 0
    groups = {0: 1}                       # removed amount -> signed number of subsets
    for l, h in zip(lows, highs):
        w = h - l + 1
        nxt = dict(groups)
        for removed, sgn in groups.items():
            if removed + w <= t:
                nxt[removed + w] = nxt.get(removed + w, 0) - sgn
        groups = nxt
    return sum(sgn * _free(t - removed, r) for removed, sgn in groups.items())
