"""Never land on a multiple of m.

The total is unbounded, so backward induction needs a starting line. Write k m < n < (k + 1) m for a total n
in "block" k, and call n risky if the next multiple is within reach of one roll: (k + 1) m - n <= 6.

1. A roll from a total that is not risky is free: it cannot lose and it raises the total. So never stop there.
2. Every multiple you get past costs a risk of at least 1/6: the roll that reaches or passes it is made from a
   distance d <= 6, and given that it gets that far it lands exactly on it with probability 1 / (7 - d) >= 1/6.
   So from block k the expected number of further multiples you get past is at most 5/6 + (5/6)^2 + ... = 5,
   and the payout is below the next multiple after the last one passed:

       V(n) <= (k + 6) m - 1          for every n in block k.

3. At a risky total n in block k, a roll loses everything with probability exactly 1/6 and otherwise lands in
   block k or k + 1, so it is worth at most (5/6) ((k + 7) m - 1). Stopping pays n >= (k + 1) m - 6, which is
   at least as much as soon as k >= 29 + 31 / m. For m >= 6 that holds for every k >= 35.

So in block 35 the decision is known: stop at the six risky totals 36 m - 6 .. 36 m - 1. Nothing above them is
needed, because the recursion looks at most six totals ahead. From there,

    V(n) = max( n, (1/6) * sum_{j=1..6} V(n + j) ),       V = 0 at positive multiples of m,

is filled in downwards, and the game is worth (1/6) * sum_{j=1..6} V(j) (at a total of 0 you have nothing to
lose, so you roll). The same table answers should_stop for totals below 36 m; above it, steps 1 and 3 give the
answer directly: stop exactly when the total is risky.

Fractions keep the stop-or-roll comparisons exact (m = 7 has exact ties at 15..20).

Time and space O(m) per value of m (36 m states), cached.
"""
from fractions import Fraction
from functools import lru_cache

BLOCKS = 36          # stopping at every risky total is proved optimal from block 35 on (see above)


@lru_cache(maxsize=None)
def _solve(m: int):
    top = BLOCKS * m
    v = [Fraction(0)] * (top + 1)                 # v[n] stays 0 at multiples of m
    stop = [False] * (top + 1)
    for n in range(top - 1, 0, -1):
        if n % m == 0:
            continue
        if n >= top - 6:                          # risky totals of block 35: stop (proved)
            v[n], stop[n] = Fraction(n), True
            continue
        roll = sum(v[n + 1:n + 7]) / 6
        stop[n] = n >= roll                       # stop when indifferent
        v[n] = max(Fraction(n), roll)
    return float(sum(v[1:7]) / 6), stop


def game_value(m: int) -> float:
    return _solve(m)[0]


def should_stop(m: int, total: int) -> bool:
    if total < BLOCKS * m:
        return _solve(m)[1][total]
    return m - total % m <= 6                     # far out: stop exactly when a multiple is within reach
