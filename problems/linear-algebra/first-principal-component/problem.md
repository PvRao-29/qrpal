---
title: First Principal Component
difficulty: Medium
order: 12
minutes: 25
tags: pca, power iteration, eigenvalues
refs: Kolter & Do, Linear Algebra Review, §3.13 (maximising a quadratic form on the unit sphere), §4.6 (eigenvalues as optimisation); MIT Quant Bible, §4.3 (principal components); Max Dama on Automated Trading, §6.2 (keeping the largest-eigenvalue directions of a sample covariance)
---
\(A\) is a covariance matrix: \(n \times n\), symmetric and positive semidefinite, given as a list of rows. Its
first principal component is the unit direction \(x\) along which the variance \(x^\top A x\) is largest. That
largest variance is the top eigenvalue of \(A\).

There is no eigen-solver in the standard library, so you have to compute it yourself.

```
top_eigenvalue(A: list) -> float          # the largest eigenvalue of A
explained_variance(A: list) -> float      # largest eigenvalue / trace(A): the share of total variance it carries
```

### Example
```
top_eigenvalue([[2, 1], [1, 2]])                    -> 3.0
explained_variance([[2, 1], [1, 2]])                -> 0.75
top_eigenvalue([[1, 0, 0], [0, 2, 0], [0, 0, 5]])   -> 5.0
```

### Follow-up: the direction itself
```
top_eigenvector(A: list) -> list
```
Return the eigenvector for the largest eigenvalue, scaled to **unit length**, with the sign chosen so that its
entry of largest absolute value is **positive**.

```
top_eigenvector([[5, 2], [2, 2]])  -> [0.894427, 0.447214]      # (2, 1) / sqrt(5), eigenvalue 6
```

### Constraints and conventions
- \(1 \le n \le 8\). \(A\) is exactly symmetric and positive semidefinite (it may be singular).
- **Eigenvalue gap.** Write \(\lambda_1 \ge \lambda_2\) for the two largest eigenvalues. Every test has
  \(\lambda_2 \le 0.9\,\lambda_1\). Follow-up tests have \(\lambda_2 \le 0.8\,\lambda_1\), and in the top
  eigenvector the largest absolute entry beats the next largest by at least 0.05, so the sign rule is never
  ambiguous.
- Iterate until your answer has converged, not for a fixed handful of steps. Eigenvalues and variance shares
  are checked to a relative tolerance of \(10^{-6}\); each eigenvector entry to an absolute \(10^{-6}\). An
  eigenvalue estimate settles well before the vector does, so for the follow-up judge convergence by the vector.
- One visible test has a top eigenvector exactly orthogonal to \((1, 1, \dots, 1)\). Choose your starting
  vector with that in mind.
- The zero matrix has top eigenvalue `0.0`. If the trace is zero, `explained_variance` returns `None`.

### What the interviewer is probing
- Do you know that the maximum of \(x^\top A x\) over unit vectors is the top eigenvalue, and can you show it?
- Can you produce an eigenvector with nothing but matrix-vector products, and say how fast it converges?
- Do you know when the method fails (a bad starting vector, no gap between the top two eigenvalues)?
