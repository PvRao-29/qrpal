---
title: Determinant by Elimination
difficulty: Medium
order: 6
minutes: 20
tags: determinant, elimination, pivoting
refs: Kolter & Do, Linear Algebra Review, §3.10 (the determinant), §3.12 (determinant as the product of the eigenvalues); Zhou, ch. 3.6 (Determinant, eigenvalue and eigenvector)
---
Compute the determinant of an \(n \times n\) matrix \(A\), given as a list of rows.

```
det(A: list) -> float
```

The textbook definition (expand along a row, recurse on the minors) produces \(n!\) terms. Yours has to run in
\(O(n^3)\): the hidden tests go up to \(n = 12\), and the Complexity view times your function up to
\(n = 160\).

### Example
```
det([[1, 3], [3, 2]])                    -> -7.0    # the rows span a parallelogram of area 7
det([[0, 1], [1, 0]])                    -> -1.0
det([[2, 7, 1], [0, 3, 5], [0, 0, 4]])   -> 24.0
det([[1, 2, 3], [4, 5, 6], [7, 8, 9]])   -> 0.0
```

### Follow-up: a determinant you should not compute
Let \(J\) be the \(n \times n\) matrix whose entries are all 1. Return the determinant of \(aI + bJ\), the matrix
with \(a + b\) on the diagonal and \(b\) everywhere else.

```
det_shifted_ones(n: int, a: float, b: float) -> float
```

```
det_shifted_ones(2, 1, 1)       -> 3.0       # [[2, 1], [1, 2]]
det_shifted_ones(4, 0.5, 0.5)   -> 0.3125
```

With \(a = 1 - \rho\) and \(b = \rho\) this is the correlation matrix of \(n\) variables that all have the same
pairwise correlation \(\rho\). The hidden tests use \(n\) up to 3000, so building the matrix and eliminating is
not an option: find the closed form.

### Constraints and conventions
- `det`: \(1 \le n \le 12\) in the tests; entries are integers or short decimals with absolute value at most 10.
- **Pivoting and numerical zero.** In each column use the entry of largest absolute value (on or below the
  diagonal) as the pivot. If that entry is below \(10^{-9}\) in absolute value, the matrix is singular: return
  `0.0`. Singular test matrices are small and exactly singular.
- `det_shifted_ones`: \(1 \le n \le 3000\); \(a\) and \(b\) are any reals (either may be zero or negative).
  Parameters are chosen so that the answer is an ordinary-sized float.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero).

### What the interviewer is probing
- Do you know what each row operation does to a determinant, including the sign flip on a swap?
- Can you say why nobody computes determinants by cofactor expansion, and what elimination costs instead?
- In the follow-up, do you look for structure in the matrix before reaching for an algorithm, and can you
  check your formula against small cases you can do by hand?
