"""Drop Dead.

State: the number of dice still alive. A die survives a throw with probability q = (live faces) / sides, and a
surviving die shows a = (average of the live faces) on average. Throwing n dice leaves j of them alive with
probability

    P(n, j) = C(n, j) q^j (1 - q)^(n - j).

If all n survive (probability q^n) the throw scores n a on average and the game is back in state n; if j < n
survive it scores nothing and moves to state j. With E(0) = 0:

    E(n) = q^n (n a + E(n)) + sum_{j=1..n-1} P(n, j) E(j)

    E(n) = ( n a q^n + sum_{j=1..n-1} P(n, j) E(j) ) / (1 - q^n).

Standard game: faces 2 and 5 are dead, so q = 2/3 and a = (1 + 3 + 4 + 6) / 4 = 3.5.
E = 7, 56/5, 1302/95, 3752/247, 837242/52117, ... for 1, 2, 3, 4, 5 dice.

Time O(dice^2), space O(dice).
"""
from math import comb


def expected_score_general(dice: int, sides: int, dead: list) -> float:
    dead = set(dead)
    live = [f for f in range(1, sides + 1) if f not in dead]
    if not live:
        return 0.0                               # every face kills: nothing is ever scored
    q = len(live) / sides
    a = sum(live) / len(live)
    e = [0.0] * (dice + 1)
    for n in range(1, dice + 1):
        clean = q ** n
        fewer = sum(comb(n, j) * q ** j * (1.0 - q) ** (n - j) * e[j] for j in range(1, n))
        e[n] = (n * a * clean + fewer) / (1.0 - clean)
    return e[dice]


def expected_score(dice: int) -> float:
    return expected_score_general(dice, 6, [2, 5])
