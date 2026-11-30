"""Will they meet?

Plot the two arrival times as a point (x, y) in the unit square; every point is equally likely, so a
probability is an area. With A arriving at x and B at y they MISS each other in two corner triangles:

    y - x > wait_a   (B turns up after A has left):  a right triangle with legs 1 - wait_a
    x - y > wait_b   (A turns up after B has left):  a right triangle with legs 1 - wait_b

    P(meet) = 1 - (1 - wait_a)^2 / 2 - (1 - wait_b)^2 / 2

Polygon: n pieces close up into a polygon exactly when no piece is at least half the stick. At most one piece
can be that long, so the events "piece i >= 1/2" are disjoint, and each has probability (1/2)^(n-1) (the
pieces are exchangeable, and the leftmost piece is >= 1/2 iff all n - 1 cuts land in the right half).

    P(polygon) = 1 - n / 2^(n-1)

Time O(1), space O(1).
"""


def meeting_probability(wait_a: float, wait_b: float) -> float:
    return 1.0 - 0.5 * (1.0 - wait_a) ** 2 - 0.5 * (1.0 - wait_b) ** 2


def polygon_probability(n: int) -> float:
    return 1.0 - n / 2.0 ** (n - 1)
