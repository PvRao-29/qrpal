"""Labelled trees through Prufer codes.

Encode: repeatedly remove the smallest-labelled leaf and write down its neighbour, until two vertices remain: a
sequence of n - 2 labels. Decode: a vertex appears in the code (degree - 1) times, so the leaves of the tree are
exactly the labels missing from the code; the first removed leaf is the smallest of them, and it was joined to
code[0]; remove it, decrement code[0]'s remaining count (it becomes a leaf when that count hits zero), and repeat.
The last two vertices left are joined. Both maps invert each other, so trees on n labelled vertices are in
bijection with the n^(n-2) sequences over {1..n} of length n - 2: Cayley's formula.

Linear-time versions: keep a pointer to the smallest leaf not yet used; after removing a leaf, if its neighbour
becomes a leaf with a smaller label than the pointer, it is the next leaf at once, otherwise advance the pointer.

Degrees (follow-up): vertex i appears d_i - 1 times in the code, so the trees with degree sequence d correspond to
arrangements of a multiset: (n - 2)! / prod (d_i - 1)!, when every d_i >= 1 and sum d_i = 2(n - 1); otherwise 0.

Time O(n) for encode and decode, O(n) big-integer work for the counts; space O(n).
"""
import math


def count_trees(n):
    return 1 if n <= 2 else n ** (n - 2)


def prufer_encode(n, edges):
    adj_deg = [0] * (n + 1)
    nbrs_xor = [0] * (n + 1)              # xor of neighbours: the last remaining one is the neighbour
    for u, v in edges:
        adj_deg[u] += 1
        adj_deg[v] += 1
        nbrs_xor[u] ^= v
        nbrs_xor[v] ^= u
    code = []
    ptr = 1
    while adj_deg[ptr] != 1:
        ptr += 1
    leaf = ptr
    for _ in range(n - 2):
        nb = nbrs_xor[leaf]
        code.append(nb)
        adj_deg[leaf] = 0
        adj_deg[nb] -= 1
        nbrs_xor[nb] ^= leaf
        if adj_deg[nb] == 1 and nb < ptr:
            leaf = nb
        else:
            ptr += 1
            while adj_deg[ptr] != 1:
                ptr += 1
            leaf = ptr
    return code


def prufer_decode(code):
    n = len(code) + 2
    count = [0] * (n + 1)
    for x in code:
        count[x] += 1
    edges = []
    ptr = 1
    while count[ptr] != 0:
        ptr += 1
    leaf = ptr
    used = [False] * (n + 1)
    for x in code:
        edges.append(sorted((leaf, x)))
        used[leaf] = True
        count[x] -= 1
        if count[x] == 0 and x < ptr:
            leaf = x
        else:
            ptr += 1
            while count[ptr] != 0 or used[ptr]:
                ptr += 1
            leaf = ptr
    rest = [v for v in range(1, n + 1) if not used[v]]
    edges.append(rest)
    return sorted(edges)


def trees_with_degrees(degrees):
    n = len(degrees)
    if n == 1:
        return 1 if degrees[0] == 0 else 0
    if any(d < 1 for d in degrees) or sum(degrees) != 2 * (n - 1):
        return 0
    out, used = 1, 0
    for d in degrees:
        used += d - 1
        out *= math.comb(used, d - 1)
    return out
