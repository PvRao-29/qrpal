"""Independent oracle for strip tilings: the transfer matrix built by machine, no hand-derived recurrence.

The board is h rows by n columns. Pieces (all orientations) are listed as cell sets and none is more than two
columns wide. A column profile is the set of cells of the current column already covered by pieces from the
previous column. For each profile, fill_column() enumerates every way to cover the rest of the current column with
pieces lying in this column and the next (always covering the first uncovered cell, in row order, with a piece
whose first cell in column-major order is that cell) and records the profile it leaves in the next column. That
gives the transfer matrix T, and the count is (T^n)[0][0], by repeated squaring mod `mod`.
For n <= 8 a separate brute force covers the whole board cell by cell with backtracking, as a check on the matrix.
"""

DOMINO = [((0, 0), (1, 0)), ((0, 0), (0, 1))]                       # (row, col) cells
L_TROMINO = [((0, 0), (1, 0), (0, 1)), ((0, 0), (1, 0), (1, 1)), ((0, 0), (0, 1), (1, 1)), ((1, 0), (0, 1), (1, 1))]


def _anchored(pieces):
    """Each piece shifted so that its first cell in column-major order is (0, 0)."""
    out = []
    for p in pieces:
        first = min(p, key=lambda rc: (rc[1], rc[0]))
        out.append([(r - first[0], c - first[1]) for r, c in p])
    return out


def _transfer(h, pieces):
    shapes = _anchored(pieces)
    size = 1 << h
    T = [[0] * size for _ in range(size)]

    def fill(cur, nxt, start):
        r = start
        while r < h and cur >> r & 1:
            r += 1
        if r == h:
            return [nxt]
        res = []
        for sh in shapes:
            cells = [(r + dr, dc) for dr, dc in sh]
            if any(not (0 <= rr < h) or dc not in (0, 1) for rr, dc in cells):
                continue
            c2, n2, ok = cur, nxt, True
            for rr, dc in cells:
                if dc == 0:
                    if c2 >> rr & 1:
                        ok = False
                        break
                    c2 |= 1 << rr
                else:
                    if n2 >> rr & 1:
                        ok = False
                        break
                    n2 |= 1 << rr
            if ok:
                res += fill(c2, n2, r)
        return res

    for prof in range(size):
        for out in fill(prof, 0, 0):
            T[prof][out] += 1
    return T


def _mul(A, B, mod):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n) if A[i][k]) % mod for j in range(n)] for i in range(n)]


def _count(h, pieces, n, mod):
    T = _transfer(h, pieces)
    size = len(T)
    P = [[int(i == j) for j in range(size)] for i in range(size)]
    while n:
        if n & 1:
            P = _mul(P, T, mod)
        T = _mul(T, T, mod)
        n >>= 1
    return P[0][0] % mod


def _brute(h, w, pieces):
    shapes = _anchored(pieces)
    grid = [[False] * w for _ in range(h)]

    def rec():
        for c in range(w):
            for r in range(h):
                if not grid[r][c]:
                    total = 0
                    for sh in shapes:
                        cells = [(r + dr, c + dc) for dr, dc in sh]
                        if all(0 <= rr < h and 0 <= cc < w and not grid[rr][cc] for rr, cc in cells):
                            for rr, cc in cells:
                                grid[rr][cc] = True
                            total += rec()
                            for rr, cc in cells:
                                grid[rr][cc] = False
                    return total
        return 1
    return rec()


def _either(h, pieces, n, mod):
    if n <= 8:
        return _brute(h, n, pieces) % mod
    return _count(h, pieces, n, mod)


def tilings_3xn(n, mod):
    return _either(3, DOMINO, n, mod)


def tilings_2xn_tromino(n, mod):
    return _either(2, DOMINO + L_TROMINO, n, mod)


def tilings_4xn(n, mod):
    return _either(4, DOMINO, n, mod)


def check(ref):
    fails = []
    big = (1 << 61) - 1
    for n in range(0, 25):
        for name, h, pcs in (("tilings_3xn", 3, DOMINO), ("tilings_2xn_tromino", 2, DOMINO + L_TROMINO),
                             ("tilings_4xn", 4, DOMINO)):
            if ref[name](n, big) != _count(h, pcs, n, big):
                fails.append(f"{name}({n}) disagrees with the machine-built transfer matrix")
    return fails
