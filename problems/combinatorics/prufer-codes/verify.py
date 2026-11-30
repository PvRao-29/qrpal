"""Independent oracle for labelled trees.

- count_trees: n <= 6 by brute force over all (n - 1)-edge subsets of the complete graph, keeping those that connect
  every vertex (union-find); n <= 30 by Kirchhoff's matrix-tree theorem (determinant of the Laplacian with one row and
  column removed, exact rational elimination). Larger n skipped.
- prufer_encode: the definition run literally (scan for the smallest leaf every time) for n <= 3000; a heap of
  current leaves beyond that (both differ from the reference's pointer method).
- prufer_decode: the inverse built from the definition: the leaves are the labels absent from the rest of the code;
  smallest-leaf scan for n <= 3000, a heap beyond.
- trees_with_degrees: no Prufer code at all. The smallest-labelled leaf must hang off some vertex v of degree >= 2;
  removing it leaves a tree with v's degree lowered by one. The count depends only on the multiset of degrees, so a
  memoised recursion on sorted degree tuples counts the trees, for n <= 40; brute force over edge subsets for n <= 6.
"""
import heapq
import itertools
from fractions import Fraction
from functools import lru_cache


def _is_tree(n, edges):
    parent = list(range(n + 1))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for u, v in edges:
        a, b = find(u), find(v)
        if a == b:
            return False
        parent[a] = b
    return True


def _all_trees(n):
    allpairs = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
    return [e for e in itertools.combinations(allpairs, n - 1) if _is_tree(n, e)]


def count_trees(n):
    if n <= 2:
        return 1
    if n <= 6:
        return len(_all_trees(n))
    if n > 30:
        return None
    m = n - 1                                  # Laplacian of K_n without the last row/column
    A = [[Fraction(n - 1 if i == j else -1) for j in range(m)] for i in range(m)]
    det = Fraction(1)
    for c in range(m):
        piv = next(r for r in range(c, m) if A[r][c] != 0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        det *= A[c][c]
        for r in range(c + 1, m):
            f = A[r][c] / A[c][c]
            if f:
                for k in range(c, m):
                    A[r][k] -= f * A[c][k]
    return int(det)


def prufer_encode(n, edges):
    nb = [set() for _ in range(n + 1)]
    for u, v in edges:
        nb[u].add(v)
        nb[v].add(u)
    code = []
    if n <= 3000:
        alive = set(range(1, n + 1))
        for _ in range(n - 2):
            leaf = min(v for v in alive if len(nb[v]) == 1)
            (x,) = nb[leaf]
            code.append(x)
            nb[x].discard(leaf)
            alive.discard(leaf)
            nb[leaf].clear()
        return code
    leaves = [v for v in range(1, n + 1) if len(nb[v]) == 1]
    heapq.heapify(leaves)
    for _ in range(n - 2):
        leaf = heapq.heappop(leaves)
        (x,) = nb[leaf]
        code.append(x)
        nb[x].discard(leaf)
        if len(nb[x]) == 1:
            heapq.heappush(leaves, x)
    return code


def prufer_decode(code):
    n = len(code) + 2
    remaining = [0] * (n + 1)
    for x in code:
        remaining[x] += 1
    edges, removed = [], [False] * (n + 1)
    if n <= 3000:
        for x in code:
            leaf = min(v for v in range(1, n + 1) if not removed[v] and remaining[v] == 0)
            edges.append(sorted((leaf, x)))
            removed[leaf] = True
            remaining[x] -= 1
    else:
        leaves = [v for v in range(1, n + 1) if remaining[v] == 0]
        heapq.heapify(leaves)
        for x in code:
            leaf = heapq.heappop(leaves)
            edges.append(sorted((leaf, x)))
            removed[leaf] = True
            remaining[x] -= 1
            if remaining[x] == 0:
                heapq.heappush(leaves, x)
    last = [v for v in range(1, n + 1) if not removed[v]]
    edges.append(last)
    return sorted(edges)


@lru_cache(maxsize=None)
def _by_degrees(degs):
    n = len(degs)
    if n == 2:
        return 1 if degs == (1, 1) else 0
    if 1 not in degs:
        return 0
    rest = list(degs)
    rest.remove(1)                             # the smallest-labelled leaf: any leaf, by symmetry of labels
    total = 0
    for d in set(rest):
        if d >= 2:
            nxt = list(rest)
            nxt.remove(d)
            nxt.append(d - 1)
            total += rest.count(d) * _by_degrees(tuple(sorted(nxt)))
    return total


def trees_with_degrees(degrees):
    n = len(degrees)
    if n == 1:
        return 1 if degrees[0] == 0 else 0
    if n <= 6:
        return sum(1 for e in _all_trees(n)
                   if all(sum(1 for uv in e if v in uv) == degrees[v - 1] for v in range(1, n + 1)))
    if any(d < 1 for d in degrees) or sum(degrees) != 2 * (n - 1):
        return 0
    return _by_degrees(tuple(sorted(degrees)))


def covers(t):
    if t["call"] == "count_trees":
        return t["args"][0] <= 30
    if t["call"] == "trees_with_degrees":
        return len(t["args"][0]) <= 40
    return True
