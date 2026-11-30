import random
from engine.spec import fn

P = {"rtol": 1e-9, "atol": 1e-9}
N = {"rtol": 0.0, "atol": 1e-7}


def _rand_unit(rng, n):
    A = [[1.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            A[i][j] = A[j][i] = round(rng.uniform(-1, 1), 3)
    return A


def tests():
    rng = random.Random(520)
    higham = [[1.0, 1.0, 0.0], [1.0, 1.0, 1.0], [0.0, 1.0, 1.0]]
    valid = [[1.0, 0.5, 0.2], [0.5, 1.0, 0.3], [0.2, 0.3, 1.0]]
    t = [
        fn("Clip a negative eigenvalue", "psd_projection", [[1.0, 0.0], [0.0, -1.0]], expected=[[1.0, 0.0], [0.0, 0.0]], **P),
        # eigenvalues 3 and -1 along (1, 1) and (1, -1): keep 3 (1, 1)(1, 1)^T / 2
        fn("Eigenvalues 3 and -1", "psd_projection", [[1.0, 2.0], [2.0, 1.0]], expected=[[1.5, 1.5], [1.5, 1.5]], **P),
        fn("Already positive semidefinite", "psd_projection", valid, expected=valid, **P),
        fn("A 3 x 3 with one bad direction", "psd_projection", higham, **P),
        fn("A correlation matrix stays put", "nearest_correlation", valid, expected=valid, **N),
        fn("Two assets, correlation 1.5", "nearest_correlation", [[1.0, 1.5], [1.5, 1.0]],
           expected=[[1.0, 1.0], [1.0, 1.0]], **N),
        fn("Two assets, correlation -3", "nearest_correlation", [[1.0, -3.0], [-3.0, 1.0]],
           expected=[[1.0, -1.0], [-1.0, 1.0]], **N),
        # a standard 3 x 3 example: 0.7607 and 0.1573 to four decimals
        fn("Higham's example, to four decimals", "nearest_correlation", higham,
           expected=[[1.0, 0.7607, 0.1573], [0.7607, 1.0, 0.7607], [0.1573, 0.7607, 1.0]], rtol=0.0, atol=6e-5),
        fn("Higham's example", "nearest_correlation", higham, **N),
    ]
    for i in range(2):
        t.append(fn(f"Hidden: random symmetric #{i + 1}", "psd_projection", _rand_unit(rng, 4 + i), hidden=True, **P))
    for i in range(4):
        t.append(fn(f"Hidden: pairwise correlations, n = {4 + i % 3} #{i + 1}", "nearest_correlation",
                    _rand_unit(rng, 4 + i % 3), hidden=True, **N))
    stale = [[1.0, 0.9, 0.9, -0.5], [0.9, 1.0, 0.9, 0.6], [0.9, 0.9, 1.0, 0.95], [-0.5, 0.6, 0.95, 1.0]]
    t.append(fn("Hidden: a stressed correlation scenario", "nearest_correlation", stale, hidden=True, **N))
    t.append(fn("Hidden: all correlations -0.6", "nearest_correlation",
                [[1.0 if i == j else -0.6 for j in range(4)] for i in range(4)], hidden=True, **N))
    return t
