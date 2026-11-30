import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def _distinct_run(sides):
    """Roll a fair die until the last `sides` rolls are all different. State k = length of the current run of
    pairwise different rolls (0 before the first roll); state `sides` is absorbing."""
    n = sides + 1
    P = [[0.0] * n for _ in range(n)]
    P[0][1] = 1.0
    for k in range(1, sides):
        for j in range(1, k + 1):               # the new roll repeats the roll j places back: the run restarts at length j
            P[k][j] += 1 / sides
        P[k][k + 1] += (sides - k) / sides
    P[sides][sides] = 1.0
    return P


def _coupons(n):
    """Collect all n faces: state = number of distinct faces seen so far."""
    P = [[0.0] * (n + 1) for _ in range(n + 1)]
    for k in range(n):
        P[k][k] = k / n
        P[k][k + 1] = (n - k) / n
    P[n][n] = 1.0
    return P


def _ruin(n, p):
    """Gambler's ruin on 0..n: both ends absorb."""
    P = [[0.0] * (n + 1) for _ in range(n + 1)]
    P[0][0] = P[n][n] = 1.0
    for k in range(1, n):
        P[k][k + 1], P[k][k - 1] = p, 1 - p
    return P


# Two ants start on opposite vertices of an octahedron and take turns (A first) stepping to one of the four
# neighbouring vertices at random; the game ends when one steps onto the other.
# States: 0 = opposite, A to move   1 = adjacent, B to move   2 = adjacent, A to move   3 = opposite, B to move
#         4 = A stepped onto B      5 = B stepped onto A
OCTAHEDRON = [
    [0.0, 1.0, 0.0, 0.0, 0.0, 0.0],
    [0.25, 0.0, 0.5, 0.0, 0.0, 0.25],
    [0.0, 0.5, 0.0, 0.25, 0.25, 0.0],
    [0.0, 0.0, 1.0, 0.0, 0.0, 0.0],
    [0.0, 0.0, 0.0, 0.0, 1.0, 0.0],
    [0.0, 0.0, 0.0, 0.0, 0.0, 1.0],
]


def _octahedron_full():
    """The same game without any symmetry reduction: state (a, b, mover) -> index 12 a + 2 b + mover, 72 states.
    Vertices 0..5, the vertex opposite v is v ^ 1. mover 0 = A moves next. a == b is absorbing; such a state with
    mover == 1 means A has just stepped onto B."""
    idx = lambda a, b, m: 12 * a + 2 * b + m
    P = [[0.0] * 72 for _ in range(72)]
    for a in range(6):
        for b in range(6):
            for m in (0, 1):
                i = idx(a, b, m)
                if a == b:
                    P[i][i] = 1.0
                elif m == 0:
                    for v in range(6):
                        if v != a and v != a ^ 1:
                            P[i][idx(v, b, 1)] += 0.25
                else:
                    for v in range(6):
                        if v != b and v != b ^ 1:
                            P[i][idx(a, v, 0)] += 0.25
    return P


def _random_chain(rng, transient, absorbing, density):
    """Random chain with absorbing states scattered through the numbering. Row weights are small integers, and
    every transient row puts some weight on an absorbing state, so absorption is certain."""
    n = transient + absorbing
    absorb = set(rng.sample(range(n), absorbing))
    P = []
    for s in range(n):
        if s in absorb:
            P.append([1.0 if j == s else 0.0 for j in range(n)])
            continue
        w = [rng.randint(1, 9) if rng.random() < density else 0 for _ in range(n)]
        w[rng.choice(sorted(absorb))] += 1
        tot = sum(w)
        P.append([x / tot for x in w])
    start = rng.choice([s for s in range(n) if s not in absorb])
    return P, start


def tests():
    rng = random.Random(83)
    small = [[0.5, 0.5, 0.0], [0.25, 0.0, 0.75], [0.0, 0.0, 1.0]]
    exits = [[0.5, 0.2, 0.3], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    t = [
        fn("Three-state example", "expected_steps", small, 0, expected=4.0, **T),
        fn("Last six rolls of a d6 all different", "expected_steps", _distinct_run(6), 0, expected=83.2, **T),
        fn("Same chain, already holding five different rolls", "expected_steps", _distinct_run(6), 5, expected=64.8, **T),
        fn("Collect all six faces of a die", "expected_steps", _coupons(6), 0, expected=14.7, **T),
        fn("Gambler's ruin on 0..3, p = 2/3, from 1", "expected_steps", _ruin(3, 2 / 3), 1, expected=15 / 7, **T),
        fn("Octahedron ants: number of moves", "expected_steps", OCTAHEDRON, 0, expected=6.0, **T),
        fn("Start is already absorbing", "expected_steps", _ruin(4, 0.5), 4, expected=0.0, **T),
        fn("Follow-up: octahedron ants, who steps onto whom", "absorption_probs", OCTAHEDRON, 0,
           expected=[0.0, 0.0, 0.0, 0.0, 0.4, 0.6], **F),
        fn("Follow-up: gambler's ruin on 0..3, p = 2/3, from 1", "absorption_probs", _ruin(3, 2 / 3), 1,
           expected=[3 / 7, 0.0, 0.0, 4 / 7], **F),
        fn("Follow-up: fair ruin on 0..10 from 3", "absorption_probs", _ruin(10, 0.5), 3,
           expected=[0.7] + [0.0] * 9 + [0.3], **F),
        fn("Follow-up: a self-loop and two exits", "absorption_probs", exits, 0, expected=[0.0, 0.4, 0.6], **F),
        fn("Follow-up: start is already absorbing", "absorption_probs", _ruin(4, 0.5), 0,
           expected=[1.0, 0.0, 0.0, 0.0, 0.0], **F),
    ]
    P, s = _random_chain(rng, 9, 3, 0.6)
    t.append(fn("Random chain, 12 states", "expected_steps", P, s, hidden=True, **T))
    P, s = _random_chain(rng, 34, 6, 0.25)
    t.append(fn("Random chain, 40 states", "expected_steps", P, s, hidden=True, **T))
    t.append(fn("Fair ruin on 0..30 from 13", "expected_steps", _ruin(30, 0.5), 13, expected=221.0, hidden=True, **T))
    t.append(fn("A very sticky state", "expected_steps", [[1 - 2.0 ** -20, 2.0 ** -20], [0.0, 1.0]], 0,
                expected=1048576.0, hidden=True, **T))
    t.append(fn("Octahedron ants on the full 72-state chain", "expected_steps", _octahedron_full(), 2, expected=6.0,
                hidden=True, **T))
    P, s = _random_chain(rng, 9, 3, 0.6)
    t.append(fn("Random exits, 12 states", "absorption_probs", P, s, hidden=True, **F))
    P, s = _random_chain(rng, 34, 6, 0.25)
    t.append(fn("Random exits, 40 states", "absorption_probs", P, s, hidden=True, **F))
    t.append(fn("Biased ruin on 0..25, p = 0.47, from 20", "absorption_probs", _ruin(25, 0.47), 20, hidden=True, **F))
    return t
