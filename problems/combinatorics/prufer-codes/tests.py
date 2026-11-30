import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def _random_tree(n, rng):
    """A random tree from a random code, decoded naively (independent of the reference)."""
    code = [rng.randint(1, n) for _ in range(n - 2)]
    deg = [1] * (n + 1)
    for x in code:
        deg[x] += 1
    import heapq
    leaves = [v for v in range(1, n + 1) if deg[v] == 1]
    heapq.heapify(leaves)
    edges = []
    for x in code:
        leaf = heapq.heappop(leaves)
        edges.append([x, leaf] if rng.random() < 0.5 else [leaf, x])
        deg[x] -= 1
        if deg[x] == 1:
            heapq.heappush(leaves, x)
    edges.append([heapq.heappop(leaves), heapq.heappop(leaves)])
    rng.shuffle(edges)
    return edges, code


def tests():
    rng = random.Random(1516)
    t = [
        fn("Four vertices", "count_trees", 4, expected=16),
        fn("One vertex", "count_trees", 1, expected=1),
        fn("Two vertices", "count_trees", 2, expected=1),
        fn("Ten vertices", "count_trees", 10, expected=10 ** 8),
        fn("Encode a star", "prufer_encode", 4, [[1, 2], [1, 3], [1, 4]], expected=[1, 1]),
        fn("Encode a path", "prufer_encode", 4, [[3, 4], [2, 3], [1, 2]], expected=[2, 3]),
        fn("Encode a single edge", "prufer_encode", 2, [[2, 1]], expected=[]),
        fn("Encode a small tree", "prufer_encode", 7, [[1, 4], [2, 4], [3, 4], [4, 5], [5, 6], [6, 7]],
           expected=[4, 4, 4, 5, 6]),
        fn("Decode a path", "prufer_decode", [2, 3], expected=[[1, 2], [2, 3], [3, 4]]),
        fn("Decode the empty code", "prufer_decode", [], expected=[[1, 2]]),
        fn("Decode a star at 5", "prufer_decode", [5, 5, 5], expected=[[1, 5], [2, 5], [3, 5], [4, 5]]),
    ]
    t.append(fn("Count, n = 1000", "count_trees", 1000, hidden=True))
    for i, n in enumerate([12, 300, 5000]):
        edges, _ = _random_tree(n, rng)
        t.append(fn(f"Encode a random tree #{i + 1}", "prufer_encode", n, edges, hidden=True))
    edges, _ = _random_tree(10 ** 5, rng)
    t.append(fn("Encode a random tree on 10^5 vertices", "prufer_encode", 10 ** 5, edges, hidden=True))
    path = [[i, i + 1] for i in range(1, 10 ** 5)]
    rng.shuffle(path)
    t.append(fn("Encode a long path", "prufer_encode", 10 ** 5, path, hidden=True))
    for i, n in enumerate([15, 400]):
        t.append(fn(f"Decode a random code #{i + 1}", "prufer_decode", [rng.randint(1, n) for _ in range(n - 2)],
                    hidden=True))
    t.append(fn("Decode a code on 10^5 vertices", "prufer_decode", [rng.randint(1, 10 ** 5) for _ in range(10 ** 5 - 2)],
                hidden=True))
    t += [
        fn("Follow-up: a star", "trees_with_degrees", [3, 1, 1, 1], expected=1, **F),
        fn("Follow-up: two paths", "trees_with_degrees", [2, 2, 1, 1], expected=2, **F),
        fn("Follow-up: wrong total", "trees_with_degrees", [2, 2, 2, 2], expected=0, **F),
        fn("Follow-up: a degree of zero", "trees_with_degrees", [0, 2, 2, 2], expected=0, **F),
        fn("Follow-up: one vertex", "trees_with_degrees", [0], expected=1, **F),
        fn("Follow-up: paths on five vertices with given ends", "trees_with_degrees", [1, 2, 2, 2, 1], expected=6, **F),
        fn("Follow-up: random degrees", "trees_with_degrees", [1, 3, 1, 2, 1, 4, 1, 1, 3, 2, 1], hidden=True, **F),
    ]
    degs = [1] * 300
    for _ in range(298):
        degs[rng.randrange(300)] += 1
    t.append(fn("Follow-up: 300 vertices", "trees_with_degrees", degs, hidden=True, **F))
    return t
