"""Birthdays: shared pairs and birthmates.

No shared birthday among n people means person i + 1 avoids the i days already used:

    P(no match) = prod_{i=0}^{n-1} (1 - i/d),        P(shared) = 1 - that   (exactly 1 once n > d).

Using log1p / expm1 keeps the answer accurate when it is tiny; the plain running product is fine too.
min_people extends the product one person at a time until the probability reaches q. Certainty (q = 1) is
the pigeonhole principle, d + 1 people, and is returned directly rather than waiting for a float to hit 0.

Birthmate: each of the n others independently misses your day with probability 1 - 1/d, so

    P(birthmate) = 1 - (1 - 1/d)^n,        n_min = ceil( ln(1 - q) / ln(1 - 1/d) )  ~  d * ln(1 / (1 - q)),

and no finite n makes it certain.

Time O(n) for prob_shared, O(answer) for min_people, O(1) for the birthmate functions. Space O(1).
"""
import math
from typing import Optional


def prob_shared(n: int, d: int) -> float:
    if n > d:
        return 1.0
    log_no_match = sum(math.log1p(-i / d) for i in range(n))
    return -math.expm1(log_no_match)


def min_people(d: int, q: float) -> int:
    if q >= 1.0:
        return d + 1                  # pigeonhole
    n, no_match = 1, 1.0
    while 1.0 - no_match < q:
        no_match *= (d - n) / d       # person n + 1 must avoid the n days already used
        n += 1
    return n


def prob_birthmate(n: int, d: int) -> float:
    return -math.expm1(n * math.log1p(-1.0 / d))


def min_people_birthmate(d: int, q: float) -> Optional[int]:
    if q >= 1.0:
        return None                   # (1 - 1/d)^n is never 0
    n = max(1, math.ceil(math.log1p(-q) / math.log1p(-1.0 / d)))
    while n > 1 and prob_birthmate(n - 1, d) >= q:    # guard against rounding right at an integer
        n -= 1
    while prob_birthmate(n, d) < q:
        n += 1
    return n
