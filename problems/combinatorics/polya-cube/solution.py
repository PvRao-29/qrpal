"""Colourings up to symmetry by Polya counting: average k^(number of cycles) over the symmetry group.

Cube faces, rotation group of order 24, by cycle type on the 6 faces:
    identity                              1 element    6 cycles of length 1
    90/270 degrees about a face axis      6 elements   1, 1, 4
    180 degrees about a face axis         3 elements   1, 1, 2, 2
    120/240 degrees about a vertex axis   8 elements   3, 3
    180 degrees about an edge axis        6 elements   2, 2, 2
so cube_faces(k) = (k^6 + 3 k^4 + 12 k^3 + 8 k^2) / 24.

n x n grid. Rotation by 90 or 270 degrees: cells form 4-cycles, plus the centre when n is odd: ceil(n^2 / 4) cycles.
180 degrees: ceil(n^2 / 2). Reflections in a horizontal or vertical midline: n * ceil(n / 2) cycles. Reflections in a
diagonal: n (n + 1) / 2 (the n diagonal cells are fixed, the rest pair up). Rotation group: 4 elements; full
symmetry group of the square: 8.

Fixed counts (follow-up): a rotation with cycle lengths L_1, ..., L_m fixes a colouring with counts c iff the cycles
can be given colours so that each colour's cycles add up to c_i. Count those assignments by a small DP over the
cycles (state: how many faces of each colour are still needed), sum over the 24 rotations with their cycle types,
divide by 24.

Time: O(1) big-integer powers; the follow-up is a DP over at most 6 cycles.
"""
CUBE_TYPES = [(1, [1] * 6), (6, [1, 1, 4]), (3, [1, 1, 2, 2]), (8, [3, 3]), (6, [2, 2, 2])]


def cube_faces(k):
    return sum(m * k ** len(cyc) for m, cyc in CUBE_TYPES) // 24


def _grid_terms(n, k, reflections):
    terms = [k ** (n * n), k ** ((n * n + 3) // 4), k ** ((n * n + 1) // 2), k ** ((n * n + 3) // 4)]
    if reflections:
        half = n * ((n + 1) // 2)
        diag = n * (n + 1) // 2
        terms += [k ** half, k ** half, k ** diag, k ** diag]
    return terms


def grid_rotations(n, k):
    return sum(_grid_terms(n, k, False)) // 4


def grid_symmetries(n, k):
    return sum(_grid_terms(n, k, True)) // 8


def _assignments(cycles, counts):
    memo = {}

    def rec(i, need):
        if i == len(cycles):
            return 1 if not any(need) else 0
        key = (i, need)
        if key in memo:
            return memo[key]
        tot = 0
        for c in range(len(need)):
            if need[c] >= cycles[i]:
                nxt = list(need)
                nxt[c] -= cycles[i]
                tot += rec(i + 1, tuple(nxt))
        memo[key] = tot
        return tot
    return rec(0, tuple(counts))


def cube_faces_counts(counts):
    if sum(counts) != 6 or any(c < 0 for c in counts):
        return 0
    return sum(m * _assignments(cyc, counts) for m, cyc in CUBE_TYPES) // 24
