import random
from decimal import Decimal, localcontext
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}
M7 = 10**9 + 7
BIG = 10**18


def _by_polynomial(c1, c2, a0, a1, n, mod):
    """a_n mod `mod` by reducing x^n modulo x^2 - c1 x - c2 (independent of the matrix method in solution.py).
    If x^n = p x + q (mod the characteristic polynomial) then a_n = p a_1 + q a_0."""
    def mul(u, v):
        hi = u[0] * v[0]                                    # coefficient of x^2, replaced by c1 x + c2
        return ((u[0] * v[1] + u[1] * v[0] + hi * c1) % mod, (u[1] * v[1] + hi * c2) % mod)
    result, base = (0, 1 % mod), (1 % mod, 0)
    while n:
        if n & 1:
            result = mul(result, base)
        base = mul(base, base)
        n >>= 1
    return (result[0] * a1 + result[1] * a0) % mod


def _rec(name, c1, c2, a0, a1, n, mod, **kw):
    kw.setdefault("expected", _by_polynomial(c1, c2, a0, a1, n, mod))
    return fn(name, "linear_recurrence", c1, c2, a0, a1, n, mod, **kw)


def _exact_power(P, n):
    """P^n in 60-digit decimal arithmetic (the entries of P are taken as the exact decimals they are written as)."""
    size = len(P)
    with localcontext() as ctx:
        ctx.prec = 60
        result = [[Decimal(int(i == j)) for j in range(size)] for i in range(size)]
        base = [[Decimal(repr(v)) for v in row] for row in P]

        def mul(A, B):
            return [[sum(A[i][k] * B[k][j] for k in range(size)) for j in range(size)] for i in range(size)]
        while n:
            if n & 1:
                result = mul(result, base)
            base = mul(base, base)
            n >>= 1
        return [[float(v) for v in row] for row in result]


def _markov(name, P, n, **kw):
    kw.setdefault("expected", _exact_power(P, n))
    return fn(name, "markov_power", P, n, **F, **kw, **T)


def _chain(rng, size, zero_p=0.25):
    """A random row-stochastic matrix with three-decimal entries that sum to exactly 1 as decimals."""
    P = []
    for i in range(size):
        w = [0 if rng.random() < zero_p else rng.randint(1, 999) for _ in range(size)]
        if sum(w) == 0:
            w[i] = 1
        row = [round(v / sum(w), 3) for v in w]
        j = max(range(size), key=row.__getitem__)
        row[j] = round(1 - (sum(row) - row[j]), 3)
        P.append(row)
    return P


WEATHER = [[0.9, 0.1], [0.5, 0.5]]
RUIN = [[1.0, 0.0, 0.0, 0.0, 0.0], [0.5, 0.0, 0.5, 0.0, 0.0], [0.0, 0.5, 0.0, 0.5, 0.0], [0.0, 0.0, 0.5, 0.0, 0.5],
        [0.0, 0.0, 0.0, 0.0, 1.0]]
THREE = [[0.7, 0.2, 0.1], [0.3, 0.4, 0.3], [0.2, 0.3, 0.5]]


def tests():
    rng = random.Random(1111)
    # small n first; the tests that need O(log n) go last, so a step-by-step loop still gets a verdict on the rest
    light = [
        _rec("Fibonacci: the 10th term", 1, 1, 0, 1, 10, 1000, expected=55),
        _rec("Fibonacci: the 90th term, no reduction needed", 1, 1, 0, 1, 90, 10**30, expected=2880067194370816120),
        _rec("n = 0 returns a0", 5, 3, 7, 11, 0, 1000, expected=7),
        _rec("n = 2 is one step of the rule", 5, 3, 7, 11, 2, 1000, expected=76),
        _rec("Negative terms: the answer is still in 0..mod-1", -1, 0, 1, -1, 7, 1000, expected=999),
        _rec("Random recurrence, small n", rng.randint(-9, 9), rng.randint(-9, 9), 3, -4, 37, 10**6 + 3, hidden=True),
    ]
    heavy = [
        _rec("Fibonacci at n = 10^18", 1, 1, 0, 1, BIG, M7, expected=209783453),
        _rec("Arithmetic progression at n = 10^18: a_n = n", 2, -1, 0, 1, BIG, M7, expected=49),
        _rec("Geometric progression at n = 10^18: a_n = 3^n", 3, 0, 1, 3, BIG, M7, expected=pow(3, BIG, M7)),
        _rec("Alternating sign at a huge odd n", -1, 0, 1, -1, BIG - 1, 1000, expected=999),
    ]
    for i in range(3):
        c1, c2, a0, a1 = (rng.randint(-50, 50) for _ in range(4))
        mod = rng.choice([M7, 998244353, 10**9, 2**61 - 1, 97])
        heavy.append(_rec(f"Random recurrence #{i + 1}", c1, c2, a0, a1, rng.randint(10**17, 10**18), mod, hidden=True))

    light += [
        _markov("Follow-up: zero steps is the identity", WEATHER, 0, expected=[[1.0, 0.0], [0.0, 1.0]]),
        _markov("Follow-up: two steps", WEATHER, 2, expected=[[0.86, 0.14], [0.7, 0.3]]),
        _markov("Follow-up: random chain, 50 steps", _chain(rng, 3), 50, hidden=True),
    ]
    heavy += [
        _markov("Follow-up: a billion steps reaches the stationary distribution", WEATHER, 10**9,
                expected=[[5 / 6, 1 / 6], [5 / 6, 1 / 6]]),
        _markov("Follow-up: three states, a billion steps", THREE, 10**9),
        _markov("Follow-up: a periodic chain never settles", [[0.0, 1.0], [1.0, 0.0]], 999999999,
                expected=[[0.0, 1.0], [1.0, 0.0]]),
        _markov("Follow-up: gambler's ruin ends at a barrier", RUIN, 10**9,
                expected=[[1.0, 0.0, 0.0, 0.0, 0.0], [0.75, 0.0, 0.0, 0.0, 0.25], [0.5, 0.0, 0.0, 0.0, 0.5],
                          [0.25, 0.0, 0.0, 0.0, 0.75], [0.0, 0.0, 0.0, 0.0, 1.0]]),
    ]
    for i, (size, n) in enumerate([(4, rng.randint(10**6, 10**7)), (5, rng.randint(10**8, 10**9)), (6, 10**9)]):
        heavy.append(_markov(f"Follow-up: random chain #{i + 1}", _chain(rng, size), n, hidden=True))
    return light + heavy


def scale(n):
    return fn(f"n={n}", "linear_recurrence", 3, -2, 5, 7, n, M7)


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [10**3, 10**4, 10**5, 10**6, 10**7, 10**9, 10**12, 10**15, 10**18], "label": "n = index of the term",
         "per_op": False, "max_single": 0.25}
