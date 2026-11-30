"""Two-player Pig to a target, solved exactly layer by layer.

State (i, j, k): the player to move has banked i, the opponent j, and the current turn total is k (i + k < target).
P(i, j, k) = probability that the player to move wins with optimal play by both:
    roll  = (1/s) [ (1 - P(j, i, 0))  +  sum_{r=2}^{s} (1 if i + k + r >= target else P(i, j, k + r)) ]
    hold  = 1 - P(j, i + k, 0)        (only for k >= 1)
    P     = max(roll, hold).

Order of computation: holding moves to a pair of banked scores with a larger sum, and rolling either stays in the
same pair (higher k) or busts, which hands the move to (j, i, 0) with the SAME pair of scores. So process the pairs
{(i, j), (j, i)} by decreasing i + j; the only cycle is between x = P(i, j, 0) and y = P(j, i, 0).

Within a pair, for a fixed y the values P(i, j, k) for k = high .. 0 follow by backward recursion, and each is an
affine function alpha + beta y once the roll/hold choices are fixed. Policy iteration: fix the choices that are
greedy at the current (x, y), solve the two affine equations x = a + b y, y = a' + b' x exactly, recompute the greedy
choices at the new point, and repeat until the choices stop changing (they do after a few rounds: the map is a
contraction because every turn has a positive chance of not busting).

Time O(T^3 s) for target T (T^2 pairs, T turn totals, s faces, a few policy rounds); space O(T^2) for P(., ., 0)
plus O(T) per pair.
"""


def _solve(target, sides):
    T, s = target, sides
    P0 = {}                                   # P(i, j, 0) for finished pairs

    def sweep(i, j, y, x_now):
        """Turn values for the mover with banked i vs j, given y = P(j, i, 0). Returns (alpha, beta) for k = 0,
        choosing roll/hold greedily at the point where y takes its current value."""
        top = T - i                           # k ranges over 0 .. top - 1
        al, be = [0.0] * (top + s + 1), [0.0] * (top + s + 1)
        for k in range(top - 1, -1, -1):
            ra, rb = 1.0 / s, -1.0 / s        # bust: (1 - y) / s
            for r in range(2, s + 1):
                if k + r >= top:
                    ra += 1.0 / s
                else:
                    ra += al[k + r] / s
                    rb += be[k + r] / s
            if k >= 1:
                ha = 1.0 - P0[(j, i + k)] if i + k < T else 1.0
                if ha > ra + rb * y:
                    al[k], be[k] = ha, 0.0
                    continue
            al[k], be[k] = ra, rb
        return al[0], be[0]

    for total in range(2 * (T - 1), -1, -1):
        for i in range(max(0, total - (T - 1)), min(T - 1, total) + 1):
            j = total - i
            if i > j:
                continue
            x = y = 0.5
            for _ in range(200):
                a, b = sweep(i, j, y, x)
                if i == j:
                    nx = a / (1 - b)
                    ny = nx
                else:
                    a2, b2 = sweep(j, i, x, y)
                    nx = (a + b * a2) / (1 - b * b2)
                    ny = a2 + b2 * nx
                if abs(nx - x) < 1e-16 and abs(ny - y) < 1e-16:
                    x, y = nx, ny
                    break
                x, y = nx, ny
            P0[(i, j)], P0[(j, i)] = x, y
    return P0


def _turn_value(target, sides, P0, i, j, k):
    T, s = target, sides
    memo = {}

    def V(kk):
        if i + kk >= T:
            return 1.0
        if kk in memo:
            return memo[kk]
        roll = (1 - P0[(j, i)]) / s + sum(V(kk + r) for r in range(2, s + 1)) / s
        best = max(roll, 1 - P0[(j, i + kk)] if (kk >= 1 and i + kk < T) else roll)
        memo[kk] = best
        return best

    for kk in range(T - i, -1, -1):           # fill from the top so the recursion stays shallow
        V(kk)
    return V(k)


def win_probability(target, sides):
    return _solve(target, sides)[(0, 0)]


def state_win_probability(target, sides, me, opp, turn):
    P0 = _solve(target, sides)
    return _turn_value(target, sides, P0, me, opp, turn)
