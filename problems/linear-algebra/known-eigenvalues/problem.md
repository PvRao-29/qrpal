---
title: Eigenvalues on Sight
difficulty: Medium
order: 4
minutes: 20
tags: eigenvalues, rank one, correlation matrix
refs: Kolter & Do, Linear Algebra Review, §3.12 (eigenvalues: trace, determinant, inverse), §3.13 (symmetric matrices); Max Dama on Automated Trading, §3.3 (the eigenvalues of a v v' matrix), §6.2 (risk of N equally correlated strategies)
---
Some matrices come up so often that you are expected to write their eigenvalues down without running an
algorithm. Derive the eigenvalues of these three families.

```
eigs_2x2(a: float, b: float, d: float) -> list        # the symmetric matrix [[a, b], [b, d]]
eigs_rank_one(v: list) -> list                        # the n x n matrix v v', whose [i][j] entry is v[i] * v[j]
eigs_equicorrelation(n: int, rho: float) -> list      # n x n: 1 on the diagonal, rho everywhere else
```

Each function returns **all** eigenvalues as a list, repeated according to multiplicity, **largest first**
(so the list has 2, `len(v)` and `n` entries respectively).

### Example
```
eigs_2x2(1, 0.5, 1)             -> [1.5, 0.5]
eigs_2x2(1, 2, 4)               -> [5.0, 0.0]
eigs_rank_one([3, 4])           -> [25.0, 0.0]         # the matrix [[9, 12], [12, 16]]
eigs_equicorrelation(3, 0.5)    -> [2.0, 0.5, 0.5]
```

### Follow-up: two consequences
```
min_equicorrelation(n: int) -> float
eigs_inverse_and_shift(eigs: list, c: float) -> list
```

- `min_equicorrelation(n)`: \(n \ge 2\) random variables all have the same pairwise correlation \(\rho\).
  Return the smallest value \(\rho\) can take.
- `eigs_inverse_and_shift(eigs, c)`: `eigs` lists the eigenvalues of an invertible matrix \(A\) (real, with
  multiplicity, largest first, none equal to zero). Return the eigenvalues of \(A^{-1} + cI\), largest first.

```
min_equicorrelation(2)                  -> -1.0
eigs_inverse_and_shift([4, 2, 1], 0)    -> [1.0, 0.5, 0.25]
eigs_inverse_and_shift([2, -1], 1)      -> [1.5, 0.0]
```

### Constraints and conventions
- Lists have between 1 and 12 entries; \(1 \le n \le 12\) for `eigs_equicorrelation` and \(2 \le n \le 400\) for
  `min_equicorrelation`.
- \(-1 \le \rho \le 1\). `eigs_equicorrelation` returns the eigenvalues of the matrix as defined even when
  \(\rho\) is negative enough that it is no longer a valid correlation matrix.
- `v` may be the zero vector. Eigenvalues may be negative.
- Each number is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero), in order.

### What the interviewer is probing
- Do you use what you already know about a matrix (its trace, determinant and rank) before expanding a
  characteristic polynomial?
- Can you say what happens to eigenvalues and eigenvectors when a matrix is shifted by a multiple of the
  identity, or inverted?
- Can you connect the smallest eigenvalue of a correlation matrix to a statement about what correlations are
  possible at all?
