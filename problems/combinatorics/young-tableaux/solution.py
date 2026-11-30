"""Standard Young tableaux: the hook length formula, multi-candidate ballots and involutions.

A standard Young tableau of shape lambda (rows of lengths l_1 >= l_2 >= ...) fills the n cells with 1..n increasing
along rows and down columns. Hook length formula: f^lambda = n! / prod_cells h(c), where h(c) = 1 + (cells to the
right of c) + (cells below c). Computed as an exact integer.

Ballots. Read the ballots in order and put ballot number t into the row of its candidate: the counts stay weakly
ordered (candidate 1 >= candidate 2 >= ...) at every moment iff the rows are always a valid shape, i.e. iff the
filling is a standard tableau. So the number of good orders is f^lambda with lambda = the vote counts, out of the
multinomial n! / prod a_i! orders. Unordered votes (a_i < a_{i+1}) can never end in order: probability 0.

Follow-up: total number of tableaux with n cells. The Robinson-Schensted correspondence pairs permutations with pairs
of tableaux of the same shape (so sum (f^lambda)^2 = n!) and sends sigma^{-1} to the swapped pair; involutions are
the permutations with equal tableaux, so sum_lambda f^lambda = number of involutions, t_n = t_{n-1} + (n-1) t_{n-2}
(n is fixed, or paired with one of the other n - 1).

Time O(n) big-integer multiplications for the hook formula (O(rows * l_1) hooks), O(n) for involutions.
"""
import math
from fractions import Fraction


def tableaux(shape):
    rows = [x for x in shape if x > 0]
    n = sum(rows)
    if any(rows[i] < rows[i + 1] for i in range(len(rows) - 1)):
        return 0
    cols = [sum(1 for r in rows if r > j) for j in range(rows[0])] if rows else []
    prod = 1
    for i, r in enumerate(rows):
        for j in range(r):
            prod *= (r - j - 1) + (cols[j] - i - 1) + 1
    return math.factorial(n) // prod


def prob_ordered_count(votes):
    if any(votes[i] < votes[i + 1] for i in range(len(votes) - 1)):
        return 0.0
    n = sum(votes)
    multi = math.factorial(n)
    for a in votes:
        multi //= math.factorial(a)
    return float(Fraction(tableaux(votes), multi))


def total_tableaux(n):
    a, b = 1, 1                 # t_0, t_1
    if n == 0:
        return 1
    for m in range(2, n + 1):
        a, b = b, b + (m - 1) * a
    return b
