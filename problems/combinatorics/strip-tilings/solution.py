"""Tilings of a strip: a linear recurrence from the shape of the last column, then a matrix power.

3 x n with dominoes. n odd: 0 (3n cells). Look at how the right end of a tiling can be cut. Let a_n count tilings
of 3 x n and b_n count 3 x n boards with one corner cell of the last column missing (top or bottom: same count by
symmetry). In a full board, the last column's three cells are either all horizontal dominoes (leaving a_{n-2}), or
a vertical domino covers two of them and a horizontal one the third (two mirror cases, each leaving a board with a
corner missing, b_{n-1}). With a corner missing, the remaining two cells are a vertical domino (a_{n-1}) or two
horizontal dominoes (b_{n-2}):
    a_n = a_{n-2} + 2 b_{n-1},      b_n = a_{n-1} + b_{n-2},
and eliminating b: a_n = 4 a_{n-2} - a_{n-4}, with a_0 = 1, a_2 = 3. So c_m = a_{2m} satisfies
c_m = 4 c_{m-1} - c_{m-2}, c_0 = 1, c_1 = 3.

2 x n with dominoes and L-trominoes. Let t_n count full boards and p_n boards of length n with one extra cell
sticking out at the right (either row, same count). Ending with a vertical domino, two horizontal dominoes, or an
L-tromino that completes a jagged edge:
    t_n = t_{n-1} + t_{n-2} + 2 p_{n-2},      p_n = p_{n-1} + t_{n-1},
which collapses to t_n = 2 t_{n-1} + t_{n-3} (t_0 = 1, t_1 = 1, t_2 = 2).

4 x n with dominoes (follow-up): the states are the 16 profiles of cells in the next column already covered by
horizontal dominoes. Only 6 profiles are reachable from the empty one, and the sequence (T^n)[0][0] of the 6 x 6
transfer matrix satisfies a recurrence of order 4 (the minimal polynomial seen from the empty profile):
a_n = a_{n-1} + 5 a_{n-2} + a_{n-3} - a_{n-4}, a_0..a_3 = 1, 1, 5, 11.

Every recurrence of order r is a power of its r x r companion matrix, taken by repeated squaring mod `mod`.
Time O(r^3 log n), space O(r^2).
"""


def _matmul(A, B, mod):
    n, m, p = len(A), len(B), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) % mod for j in range(p)] for i in range(n)]


def _linear(coeffs, init, n, mod):
    """a_n for a_k = sum_i coeffs[i] a_{k-1-i}, given a_0..a_{r-1} = init."""
    r = len(coeffs)
    if n < r:
        return init[n] % mod
    M = [[c % mod for c in coeffs]] + [[1 if j == i else 0 for j in range(r)] for i in range(r - 1)]
    P = [[1 if i == j else 0 for j in range(r)] for i in range(r)]
    e = n - (r - 1)
    while e:
        if e & 1:
            P = _matmul(P, M, mod)
        M = _matmul(M, M, mod)
        e >>= 1
    state = [[init[r - 1 - i] % mod] for i in range(r)]    # (a_{r-1}, ..., a_0)
    return _matmul(P, state, mod)[0][0]


def tilings_3xn(n, mod):
    if n % 2:
        return 0
    return _linear([4, -1], [1, 3], n // 2, mod)


def tilings_2xn_tromino(n, mod):
    return _linear([2, 0, 1], [1, 1, 2], n, mod)


def tilings_4xn(n, mod):
    return _linear([1, 5, 1, -1], [1, 1, 5, 11], n, mod)
