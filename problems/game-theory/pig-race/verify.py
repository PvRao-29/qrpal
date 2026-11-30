"""Independent oracle for pig-race: plain value iteration over the whole state space, no layering and no policy
iteration.

Every state (i, j, k) starts at 0 and is updated in place (Gauss-Seidel) in an order that ignores the structure of
the game (increasing i + j, then increasing k), with P = max(roll, hold) from the rules. Sweeps continue until no
value moves by more than 1e-15, then 30 more sweeps are run. The update is a monotone contraction (a turn ends without
a bust with positive probability), so this converges to the same fixed point.

The 100-point game is too big for this (covers() skips it); that test is pinned instead to the published optimal-play
figure for standard Pig (about 53.06% for the first player).
"""


def _vi(target, sides):
    T, s = target, sides
    P = {}
    states = [(i, j, k) for tot in range(0, 2 * T - 1) for i in range(T) for j in range(T) if i + j == tot
              for k in range(T - i)]
    for st in states:
        P[st] = 0.0

    def val(i, j, k):
        roll = (1 - P[(j, i, 0)]) / s
        for r in range(2, s + 1):
            roll += (1.0 if i + k + r >= T else P[(i, j, k + r)]) / s
        if k >= 1:
            return max(roll, 1 - P[(j, i + k, 0)])
        return roll

    extra = None
    while True:
        delta = 0.0
        for st in states:
            v = val(*st)
            delta = max(delta, abs(v - P[st]))
            P[st] = v
        if extra is None and delta < 1e-15:
            extra = 30
        if extra is not None:
            extra -= 1
            if extra <= 0:
                return P


def covers(test):
    return test["args"][0] <= 30


def win_probability(target, sides):
    return _vi(target, sides)[(0, 0, 0)]


def state_win_probability(target, sides, me, opp, turn):
    return _vi(target, sides)[(me, opp, turn)]
