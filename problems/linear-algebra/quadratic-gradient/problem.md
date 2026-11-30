---
title: Gradient of a Quadratic
difficulty: Easy
order: 2
minutes: 15
tags: matrix calculus, quadratic form, optimisation
refs: Kolter & Do, Linear Algebra Review, §4.1 (the gradient), §4.2 (the Hessian), §4.3 (gradients and Hessians of quadratic and linear functions), §3.11 (quadratic forms)
---
Take the function of \(n\) real variables

$$f(x) = x^\top A x + b^\top x = \sum_{i=1}^{n}\sum_{j=1}^{n} A_{ij}\,x_i x_j + \sum_{i=1}^{n} b_i x_i ,$$

where \(A\) is an \(n \times n\) matrix (a list of rows) and \(b\), \(x\) are lists of length \(n\).
**\(A\) is not assumed to be symmetric.**

Derive the gradient and the Hessian of \(f\), then return them.

```
gradient(A: list, b: list, x: list) -> list     # [df/dx_1, ..., df/dx_n] evaluated at x
hessian(A: list) -> list                        # n x n list of rows; entry [k][l] is d2f / (dx_k dx_l)
```

### Example
With `A = [[1, 2], [0, 3]]` and `b = [1, -1]` the function is \(f(x) = x_1^2 + 2x_1x_2 + 3x_2^2 + x_1 - x_2\).

```
gradient([[1, 2], [0, 3]], [1, -1], [1, 1]) -> [5, 7]             # (2 x1 + 2 x2 + 1, 2 x1 + 6 x2 - 1) at (1, 1)
hessian([[1, 2], [0, 3]])                   -> [[2, 2], [2, 6]]
```

### Follow-up: where is the minimum?
```
minimiser(A: list, b: list) -> list     # or None
```
Return the point where \(f\) is smallest, provided there is exactly one such point. That happens precisely when
the symmetric part \(S = \tfrac12(A + A^\top)\) is positive definite. In every other case (a saddle, a maximum,
\(f\) unbounded below, or a minimum attained along a whole line) return `None`.

```
minimiser([[1, 2], [0, 3]], [1, -1]) -> [-1.0, 0.5]
minimiser([[1, 4], [0, 1]], [1, 1])  -> None          # S = [[1, 2], [2, 1]] has eigenvalues 3 and -1: a saddle
```

### Constraints and conventions
- \(1 \le n \le 6\). Entries are integers or short decimals, at most 20 in absolute value.
- **Deciding definiteness.** Treat \(S\) as positive definite when its smallest eigenvalue is above
  \(10^{-9}\). The tests are clear-cut: the smallest eigenvalue of \(S\) is either at least 0.1, or it is at most
  zero (exactly zero up to rounding, or clearly negative). Any standard test with a small tolerance (Cholesky
  pivots, leading principal minors, eigenvalues) gives the same verdict on them.
- Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero). Integers or floats
  are both fine.

### What the interviewer is probing
- Do you differentiate from the definition (index by index, or by expanding \(f(x + h)\)) instead of quoting
  \(2Ax\), which is only correct for a symmetric \(A\)?
- Do you see that a quadratic form only depends on the symmetric part of its matrix, so that convexity is a
  property of \(S\), not of \(A\) or of the eigenvalues of \(A\)?
- Can you turn the result into the normal equations, ridge regression or mean-variance weights in one line?
