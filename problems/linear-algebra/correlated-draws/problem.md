---
title: Correlated Draws
difficulty: Medium
order: 11
minutes: 25
tags: cholesky, covariance, simulation
refs: Zhou, ch. 3.6 (LU decomposition and Cholesky decomposition; Positive semidefinite/definite matrix); Kolter & Do, Linear Algebra Review, §3.11 (positive definite matrices)
---
A random number generator hands you **independent** standard normal draws. A simulation of \(n\) assets needs
draws whose covariance matrix is a given `cov`. The standard recipe is to factor
\(\texttt{cov} = L L^\top\), with \(L\) lower triangular and a positive diagonal (the Cholesky factor), and to
send the vector of independent draws \(z\) to \(Lz\).

```
correlate(cov: list, z: list) -> list     # the vector L z
```

`cov` is an \(n \times n\) symmetric positive definite matrix (a list of rows) and `z` is a list of \(n\) numbers.

### Example
```
correlate([[1, 0.6], [0.6, 1]], [1, 1])    -> [1.0, 1.4]      # L = [[1, 0], [0.6, 0.8]]
correlate([[1, 0.6], [0.6, 1]], [0, 1])    -> [0.0, 0.8]
correlate([[4, 2], [2, 5]], [1, -1])       -> [2.0, -1.0]     # L = [[2, 0], [1, 2]]
correlate([[4, 0], [0, 9]], [1, 1])        -> [2.0, 3.0]      # no correlation: just the two volatilities
```

### Follow-up: going back, and measuring distance
The same factor answers the opposite question: given an observed vector, how unusual is it?

```
mahalanobis(x: list, mu: list, cov: list) -> float     # sqrt( (x - mu)' cov^-1 (x - mu) )
whiten(cov: list, x: list) -> list                     # the vector L^-1 x
```

`whiten` returns the independent draws that `correlate` would have turned into `x`. The Mahalanobis distance is
the multi-asset version of a z-score: the number of standard deviations between `x` and the mean `mu`, measured
in the geometry of `cov`. Compute both by solving a triangular system; do not form \(L^{-1}\) or
\(\texttt{cov}^{-1}\).

```
mahalanobis([1, 1], [0, 0], [[1, 0.6], [0.6, 1]])    -> 1.118034     # a move along the correlation
mahalanobis([1, -1], [0, 0], [[1, 0.6], [0.6, 1]])   -> 2.236068     # the same size of move against it
mahalanobis([7], [1], [[9]])                         -> 2.0          # one asset: (7 - 1) / 3
whiten([[4, 2], [2, 5]], [2, -1])                    -> [1.0, -1.0]
```

### Constraints and conventions
- \(1 \le n \le 8\). `cov` is exactly symmetric and comfortably positive definite: every number you take a
  square root of during the factorisation is at least 0.05. You do not need to handle invalid input.
- \(L\) is the lower-triangular factor with positive diagonal, so the first entry of \(Lz\) depends on
  \(z_1\) only, the second on \(z_1\) and \(z_2\), and so on. (Other square roots of `cov` exist and give other
  vectors; the tests expect this one.)
- Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero).

### What the interviewer is probing
- Can you show in one line why \(Lz\) has covariance `cov`, and say what goes wrong if you use the volatilities
  alone?
- Do you solve a triangular system instead of inverting a matrix?
- Can you explain why two moves of the same size can be one "standard deviation" apart or four, depending on
  their direction relative to the correlations?
