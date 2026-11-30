---
title: Is This a Valid Covariance Matrix?
difficulty: Medium
order: 10
minutes: 30
tags: cholesky, positive semidefinite, correlation
refs: Kolter & Do, Linear Algebra Review, §3.11 (quadratic forms, positive semidefinite and Gram matrices), §3.13 (definiteness from the eigenvalues); Zhou, ch. 3.6 (Positive semidefinite/definite matrix; LU decomposition and Cholesky decomposition); MIT Quant Bible, §7.2 (the three-correlations question)
---
Someone hands you an \(n \times n\) matrix \(A\) (a list of rows) and claims it is a covariance matrix. The
quickest check, and the first step of simulating from it, is a Cholesky factorisation.

```
cholesky(A: list) -> list      # or None
```

If \(A\) is symmetric and positive definite, return the lower-triangular matrix \(L\) with **positive diagonal**
such that \(L L^\top = A\), as an \(n \times n\) list of rows with zeros above the diagonal. Otherwise return
`None`.

### Example
```
cholesky([[4, 2], [2, 5]])       -> [[2.0, 0.0], [1.0, 2.0]]
cholesky([[1, 0.6], [0.6, 1]])   -> [[1.0, 0.0], [0.6, 0.8]]
cholesky([[1, 1], [1, 1]])       -> None      # singular: positive semidefinite but not definite
cholesky([[1, 2], [2, 1]])       -> None      # a "correlation" of 2
cholesky([[2, 1], [0, 2]])       -> None      # not symmetric
```

### Follow-up 1: semidefinite is enough
A covariance matrix only has to be positive **semi**definite: \(x^\top A x \ge 0\) for every \(x\). Two perfectly
correlated assets give `[[1, 1], [1, 1]]`, which is a perfectly good covariance matrix with no Cholesky factor
in the sense above.

```
is_positive_semidefinite(A: list) -> bool      # A is symmetric
```

```
is_positive_semidefinite([[1, 1], [1, 1]])   -> True
is_positive_semidefinite([[1, 2], [2, 1]])   -> False
```

### Follow-up 2: the third correlation
\(X\), \(Y\), \(Z\) are random variables with \(\operatorname{corr}(X, Y) = a\) and
\(\operatorname{corr}(Y, Z) = b\). Return `[lo, hi]`, the smallest and largest values that
\(\operatorname{corr}(X, Z)\) can take.

```
third_corr_range(a: float, b: float) -> list
```

```
third_corr_range(0.9, 0.8)  -> [0.458466, 0.981534]
third_corr_range(0, 0)      -> [-1.0, 1.0]
```

### Constraints and conventions
- \(1 \le n \le 6\). Entries are integers or short decimals, at most 100 in absolute value. \(-1 \le a, b \le 1\).
- **`cholesky`.** \(A\) is not symmetric if \(|A_{ij} - A_{ji}| > 10^{-9}\) for some \(i, j\). It is not positive
  definite if, at any step, the number you are about to take the square root of is below \(10^{-9}\). In the
  tests that number is always either at least 0.5 or at most \(10^{-12}\) (zero up to rounding, or negative).
- **`is_positive_semidefinite`.** The input is always symmetric. Treat it as positive semidefinite when its
  smallest eigenvalue is at least \(-10^{-9}\). The tests stay away from that boundary: every matrix is either
  exactly positive semidefinite (possibly exactly singular, such as \(B B^\top\) for an integer \(B\)) or has
  an eigenvalue below \(-0.01\). The zero matrix is positive semidefinite.
- Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero); `None` and
  booleans exactly.

### What the interviewer is probing
- Can you derive the Cholesky recursion by matching entries of \(L L^\top\), and say what a failed square root
  means?
- Do you know the difference between definite and semidefinite, and why the leading-minor test that works for
  one fails for the other?
- For the correlations: do you turn "is this set of correlations possible?" into "is this matrix positive
  semidefinite?", and can you also see it as angles between vectors?
