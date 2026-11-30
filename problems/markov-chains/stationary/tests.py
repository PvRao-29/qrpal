import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def _walk(adj):
    """Simple random walk on an undirected graph given as adjacency lists."""
    n = len(adj)
    return [[1 / len(adj[i]) if j in adj[i] else 0.0 for j in range(n)] for i in range(n)]


def _path(n):
    return _walk([[j for j in (i - 1, i + 1) if 0 <= j < n] for i in range(n)])


def _cycle(n):
    return _walk([[(i - 1) % n, (i + 1) % n] for i in range(n)])


def _complete(n):
    return _walk([[j for j in range(n) if j != i] for i in range(n)])


def _star(n):
    """Vertex 0 is the centre, 1..n-1 are leaves."""
    return _walk([list(range(1, n))] + [[0] for _ in range(n - 1)])


def _knight_adj():
    """Knight moves on an 8x8 board; square (row, col) -> index 8 * row + col, so 0 and 63 are opposite corners."""
    adj = []
    for r in range(8):
        for c in range(8):
            adj.append([8 * (r + dr) + (c + dc)
                        for dr, dc in ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1))
                        if 0 <= r + dr < 8 and 0 <= c + dc < 8])
    return adj


def _random_chain(rng, n, density):
    """Random chain with integer row weights; the cycle 0 -> 1 -> ... -> n-1 -> 0 is always present, so it is irreducible."""
    P = []
    for s in range(n):
        w = [rng.randint(1, 9) if rng.random() < density else 0 for _ in range(n)]
        w[(s + 1) % n] += 1
        tot = sum(w)
        P.append([x / tot for x in w])
    return P


def _doubly_stochastic(rng, n):
    """A mixture of the cyclic shift and three random permutations: every row and every column sums to 1."""
    perms = [[(i + 1) % n for i in range(n)]] + [rng.sample(range(n), n) for _ in range(3)]
    weights = [0.4, 0.3, 0.2, 0.1]
    P = [[0.0] * n for _ in range(n)]
    for w, perm in zip(weights, perms):
        for i in range(n):
            P[i][perm[i]] += w
    return P


def tests():
    rng = random.Random(168)
    two = [[0.7, 0.3], [0.1, 0.9]]
    flip = [[0.0, 1.0], [1.0, 0.0]]
    birth_death = [[0.5, 0.5, 0.0], [0.25, 0.5, 0.25], [0.0, 0.5, 0.5]]
    rare = [[1 - 2.0 ** -20, 2.0 ** -20], [3 * 2.0 ** -20, 1 - 3 * 2.0 ** -20]]
    knight_adj = _knight_adj()
    knight = _walk(knight_adj)
    t = [
        fn("Two states, leave 0 w.p. 0.3 and 1 w.p. 0.1", "stationary", two, expected=[0.25, 0.75], **T),
        fn("Three-state birth-death chain", "stationary", birth_death, expected=[0.25, 0.5, 0.25], **T),
        fn("Flip-flop (period 2)", "stationary", flip, expected=[0.5, 0.5], **T),
        fn("Walk on a path of 5 vertices (period 2)", "stationary", _path(5),
           expected=[0.125, 0.25, 0.25, 0.25, 0.125], **T),
        fn("Two states that almost never switch", "stationary", rare, expected=[0.75, 0.25], **T),
        fn("A single state", "stationary", [[1.0]], expected=[1.0], **T),
        fn("Follow-up: return time, two states", "mean_return_time", two, 0, expected=4.0, **F),
        fn("Follow-up: return time, flip-flop", "mean_return_time", flip, 1, expected=2.0, **F),
        fn("Follow-up: first passage 0 -> 1, two states", "mean_first_passage", two, 0, 1, expected=10 / 3, **F),
        fn("Follow-up: first passage on a 6-cycle, two steps apart", "mean_first_passage", _cycle(6), 0, 2,
           expected=8.0, **F),
        fn("Follow-up: first passage on the complete graph K5", "mean_first_passage", _complete(5), 0, 3,
           expected=4.0, **F),
        fn("Random dense chain, 8 states", "stationary", _random_chain(rng, 8, 0.8), hidden=True, **T),
        fn("Random sparse chain, 25 states", "stationary", _random_chain(rng, 25, 0.2), hidden=True, **T),
        fn("Doubly stochastic chain, 7 states", "stationary", _doubly_stochastic(rng, 7), expected=[1 / 7] * 7,
           hidden=True, **T),
        fn("Walk on a star with 11 leaves (period 2)", "stationary", _star(12), expected=[0.5] + [1 / 22] * 11,
           hidden=True, **T),
        fn("Knight on a chessboard", "stationary", knight, expected=[len(a) / 336 for a in knight_adj],
           hidden=True, **T),
        fn("Knight returns to its corner", "mean_return_time", knight, 0, expected=168.0, hidden=True, **F),
        fn("Knight from corner to opposite corner", "mean_first_passage", knight, 0, 63,
           expected=4464173644 / 20983073, hidden=True, **F),
        fn("Random return time, 12 states", "mean_return_time", _random_chain(rng, 12, 0.4), 7, hidden=True, **F),
        fn("Random first passage, 12 states", "mean_first_passage", _random_chain(rng, 12, 0.4), 3, 10,
           hidden=True, **F),
    ]
    return t
