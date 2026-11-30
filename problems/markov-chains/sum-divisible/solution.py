"""Rolling until the running sum is a multiple of n.

Only the residue of the sum mod n matters, so this is a Markov chain on {0, 1, ..., n-1}. Let E_r be the
expected number of further rolls from residue r != 0, and E_0 = 0 (done). First-step analysis:

    E_r = 1 + (1/s) * sum_{f=1..s} E_{(r + f) mod n},        r = 1..n-1

a linear system in n - 1 unknowns, solved by Gaussian elimination. Face 1 is always on the die, so every
residue can reach 0 and the system is non-singular.

From the start one roll is forced:  E = 1 + (1/s) * sum_f E_{f mod n}.  That number is always exactly n:
adding a random amount mod n is a doubly stochastic chain, its stationary distribution is uniform, and the
mean return time to residue 0 is 1 / pi_0 = n.

Time O(n^3 + n s), space O(n^2).
"""


def _solve(A, b):
    """Solve A x = b (A square, non-singular) by Gaussian elimination with partial pivoting."""
    n = len(A)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            if f:
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))) / M[r][r]
    return x


def _step(n: int, sides: int) -> list:
    """step[d] = probability that one roll moves the residue by d (mod n)."""
    step = [0.0] * n
    for f in range(1, sides + 1):
        step[f % n] += 1.0 / sides
    return step


def _from_all_residues(n: int, sides: int) -> list:
    """E[r] for r = 0..n-1, with E[0] = 0 meaning 'already at a multiple'."""
    if n == 1:
        return [0.0]
    step = _step(n, sides)
    A = [[(1.0 if r == c else 0.0) - step[(c - r) % n] for c in range(1, n)] for r in range(1, n)]
    return [0.0] + _solve(A, [1.0] * (n - 1))


def expected_rolls_until_divisible(n: int, sides: int) -> float:
    e = _from_all_residues(n, sides)
    step = _step(n, sides)
    return 1.0 + sum(step[d] * e[d] for d in range(n))


def expected_from_residue(n: int, sides: int, r: int) -> float:
    return _from_all_residues(n, sides)[r]
