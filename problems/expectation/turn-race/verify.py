"""Independent oracle for turn-race: walk the attempt schedule and add up the probability that each attempt is the
first success, in 60-digit decimals, until the probability that nobody has succeeded yet is below 1e-45.
No self-similarity argument and no closed form."""
from decimal import Decimal as D, localcontext


def _race(p, r, schedule):
    with localcontext() as c:
        c.prec = 60
        p, r = D(repr(p)), D(repr(r))
        if p == 0:
            return 0.0
        alive, a_wins, i = D(1), D(0), 0
        while alive > D("1e-45"):
            who = schedule(i)
            s = p if who == "A" else r
            if who == "A":
                a_wins += alive * s
            alive *= 1 - s
            i += 1
            if i > 10 ** 6:
                break
        return float(a_wins)


def first_player_wins(p, r):
    return _race(p, r, lambda i: "A" if i % 2 == 0 else "B")


def staggered_race(p, r):
    # A, B, B, A, A, B, B, ...: position 0 is A, then blocks of two alternate starting with B
    return _race(p, r, lambda i: "A" if i == 0 else ("B" if ((i - 1) // 2) % 2 == 0 else "A"))
