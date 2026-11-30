"""Subtraction games and Nim by the Sprague-Grundy theorem.

Single heap: g(x) = mex{ g(x - s) : s in moves, s <= x }, filled in for x = 0, 1, ..., n. For Nim every smaller
heap is reachable, so g(x) = mex{0, ..., x - 1} = x.

Sums: a position made of independent heaps is lost for the player to move iff g(h_1) XOR ... XOR g(h_k) = 0. A
winning move changes one heap h_i into a position y with g(y) = g(h_i) XOR X, where X is the total XOR; scanning heaps
in index order and the tokens taken in increasing order gives the required tie-break. (In Nim this is the usual
"reduce heap i to h_i XOR X when that is smaller".)

Time O(N |S|) to tabulate Grundy values up to N = max heap (O(1) for Nim), then O(k |S|) for the move; space O(N).
"""


def _table(n, moves):
    g = [0] * (n + 1)
    for x in range(1, n + 1):
        seen = {g[x - s] for s in moves if s <= x}
        v = 0
        while v in seen:
            v += 1
        g[x] = v
    return g


def grundy(n, moves):
    if moves is None:
        return n
    return _table(n, moves)[n]


def winning_move(heaps, moves):
    if moves is None:
        g = list(range(max(heaps, default=0) + 1))
        options = lambda h: range(1, h + 1)
    else:
        g = _table(max(heaps, default=0), moves)
        options = lambda h: sorted(s for s in moves if s <= h)
    total = 0
    for h in heaps:
        total ^= g[h]
    if total == 0:
        return None
    for i, h in enumerate(heaps):
        want = g[h] ^ total
        for s in options(h):
            if g[h - s] == want:
                return [i, s]
    return None    # unreachable: some heap always has a move to the required value
