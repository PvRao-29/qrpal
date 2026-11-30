"""Linear recurrences and Markov powers by repeated squaring.

a_n = c1 a_(n-1) + c2 a_(n-2) is one matrix step on the pair (a_n, a_(n-1)):

    [ a_n     ]   [ c1  c2 ] [ a_(n-1) ]
    [ a_(n-1) ] = [ 1   0  ] [ a_(n-2) ]        so   (a_n, a_(n-1)) = M^(n-1) (a_1, a_0).

M^e needs only about log2(e) squarings: write e in binary, square repeatedly to get M, M^2, M^4, ..., and
multiply together the powers whose bit is set. Reducing mod `mod` after every product keeps the numbers small.

markov_power is the same loop on a float matrix, with one repair. A product of stochastic matrices has rows
that sum to exactly 1, but in floating point they sum to 1 + e with |e| ~ 1e-16, and squaring doubles that
relative error: (1 + e)^2 = 1 + 2e. After 30 squarings (n ~ 10^9) the rows are off by ~1e-7. Dividing every row
by its sum after each product pins the dominant eigenvalue back to exactly 1 and stops the drift.

Time O(log n) matrix products (each O(1) for 2x2, O(s^3) for s states), extra space O(1) / O(s^2).
"""


def _mul2(A, B, mod):
    return [
        [(A[0][0] * B[0][0] + A[0][1] * B[1][0]) % mod, (A[0][0] * B[0][1] + A[0][1] * B[1][1]) % mod],
        [(A[1][0] * B[0][0] + A[1][1] * B[1][0]) % mod, (A[1][0] * B[0][1] + A[1][1] * B[1][1]) % mod],
    ]


def linear_recurrence(c1, c2, a0, a1, n, mod):
    if n == 0:
        return a0 % mod
    result = [[1, 0], [0, 1]]
    base = [[c1 % mod, c2 % mod], [1 % mod, 0]]
    e = n - 1
    while e:
        if e & 1:
            result = _mul2(result, base, mod)
        base = _mul2(base, base, mod)
        e >>= 1
    return (result[0][0] * a1 + result[0][1] * a0) % mod


def _mul(A, B):
    """A times B for stochastic matrices, with every row of the product rescaled to sum to 1."""
    cols = list(zip(*B))
    out = []
    for row in A:
        r = [sum(a * b for a, b in zip(row, col)) for col in cols]
        total = sum(r)
        out.append([v / total for v in r])
    return out


def markov_power(P, n):
    size = len(P)
    result = [[1.0 if i == j else 0.0 for j in range(size)] for i in range(size)]
    base = [[float(v) for v in row] for row in P]
    while n:
        if n & 1:
            result = _mul(result, base)
        base = _mul(base, base)
        n >>= 1
    return result
