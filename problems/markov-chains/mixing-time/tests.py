import random
from engine.spec import fn

TV = {"rtol": 1e-6, "atol": 1e-12}
G = {"tag": "Follow-up", "rtol": 1e-7, "atol": 1e-9}

TWO = [[0.9, 0.1], [0.2, 0.8]]


def lazy_cycle(m):
    """Lazy simple walk on a cycle of m points: stay 1/2, step to each neighbour 1/4."""
    P = [[0.0] * m for _ in range(m)]
    for i in range(m):
        P[i][i] += 0.5
        P[i][(i + 1) % m] += 0.25
        P[i][(i - 1) % m] += 0.25
    return P


def drift_cycle(m, up, down):
    """Walk on a cycle that steps forward with probability up and back with probability down (not reversible)."""
    P = [[0.0] * m for _ in range(m)]
    for i in range(m):
        P[i][i] += 1 - up - down
        P[i][(i + 1) % m] += up
        P[i][(i - 1) % m] += down
    return P


def clusters(c, delta):
    """Two groups of c states. Inside a group every pair of states (and every state with itself) has weight 1;
    one bridge of weight delta joins state c - 1 to state c. Each step moves along an edge with probability
    proportional to its weight."""
    m = 2 * c
    W = [[0.0] * m for _ in range(m)]
    for g in (0, c):
        for i in range(g, g + c):
            for j in range(g, g + c):
                W[i][j] = 1.0
    W[c - 1][c] = W[c][c - 1] = delta
    return [[w / sum(row) for w in row] for row in W]


def _lazy_graph(rng, m, extra):
    """Lazy walk on a random connected graph: a random spanning tree plus `extra` random edges."""
    adj = [set() for _ in range(m)]
    order = list(range(m))
    rng.shuffle(order)
    for k in range(1, m):
        a, b = order[k], order[rng.randrange(k)]
        adj[a].add(b); adj[b].add(a)
    for _ in range(extra):
        a, b = rng.sample(range(m), 2)
        adj[a].add(b); adj[b].add(a)
    return [[0.5 if i == j else (0.5 / len(adj[i]) if j in adj[i] else 0.0) for j in range(m)] for i in range(m)]


def _birth_death3(rng):
    a, d = round(rng.uniform(0.05, 0.9), 3), round(rng.uniform(0.05, 0.9), 3)
    b, c = round(rng.uniform(0.05, 0.45), 3), round(rng.uniform(0.05, 0.45), 3)
    return [[1 - a, a, 0.0], [b, 1 - b - c, c], [0.0, d, 1 - d]]


def _weighted3(rng):
    W = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(i, 3):
            W[i][j] = W[j][i] = rng.randint(0, 9) if i == j else rng.randint(1, 9)
    return [[w / sum(row) for w in row] for row in W]


def tests():
    rng = random.Random(1212)
    t = [
        fn("Two states: at the start", "tv_distance", TWO, 0, 0, expected=1 / 3, **TV),
        fn("Two states: three steps", "tv_distance", TWO, 0, 3, expected=0.343 / 3, **TV),
        fn("Lazy 6-cycle: five steps", "tv_distance", lazy_cycle(6), 0, 5, expected=81 / 512, **TV),
        fn("Two states: within 1%", "mixing_time", TWO, 0, 0.01, expected=10),
        fn("Already close enough", "mixing_time", TWO, 0, 0.5, expected=0),
        fn("Lazy 6-cycle, eps = 1/4", "mixing_time", lazy_cycle(6), 0, 0.25, expected=4),
        fn("Two clusters, bridge 1e-4", "mixing_time", clusters(5, 1e-4), 0, 0.25, expected=86648),
        fn("Lazy 20-cycle, 400 steps", "tv_distance", lazy_cycle(20), 3, 400, hidden=True, **TV),
        fn("Lazy 20-cycle, eps = 0.1", "mixing_time", lazy_cycle(20), 0, 0.1, expected=75, hidden=True),
        fn("Drifting 12-cycle (not reversible)", "mixing_time", drift_cycle(12, 0.4, 0.1), 5, 0.05, expected=46, hidden=True),
        fn("Lazy walk on a random graph", "mixing_time", _lazy_graph(rng, 15, 4), rng.randrange(15), 0.01, hidden=True),
        fn("Follow-up: two states", "spectral_gap", TWO, expected=0.3, **G),
        fn("Follow-up: two states, negative eigenvalue", "spectral_gap", [[0.1, 0.9], [0.8, 0.2]], expected=0.3, **G),
        fn("Follow-up: lazy triangle", "spectral_gap", [[0.5, 0.25, 0.25], [0.25, 0.5, 0.25], [0.25, 0.25, 0.5]],
           expected=0.75, **G),
        fn("Follow-up: path of three, periodic", "spectral_gap", [[0.0, 1.0, 0.0], [0.5, 0.0, 0.5], [0.0, 1.0, 0.0]],
           expected=0.0, **G),
        fn("Follow-up: lazy path of three", "spectral_gap", [[0.5, 0.5, 0.0], [0.25, 0.5, 0.25], [0.0, 0.5, 0.5]],
           expected=0.5, hidden=True, **G),
        fn("Follow-up: random birth-death chain", "spectral_gap", _birth_death3(rng), hidden=True, **G),
        fn("Follow-up: random weighted triangle", "spectral_gap", _weighted3(rng), hidden=True, **G),
    ]
    # slow chains last: stepping one step at a time runs out of time here.
    # Mixing times are pinned from exact Fraction iteration (small chains) or 60-digit d(t-1) > eps >= d(t).
    t += [
        fn("Two clusters, bridge 1e-7, ten million steps", "tv_distance", clusters(5, 1e-7), 2, 10 ** 7, hidden=True, **TV),
        fn("Two clusters of six, bridge 1e-5", "mixing_time", clusters(6, 1e-5), 1, 0.25, expected=1247670, hidden=True),
    ]
    return t
