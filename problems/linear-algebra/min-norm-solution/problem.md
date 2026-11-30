---
title: Least Squares Without Full Rank
difficulty: Hard
order: 15
minutes: 45
tags: least squares, pseudo-inverse, ridge
refs: Kolter & Do, Linear Algebra Review, §3.9 (range, nullspace and their orthogonal complements), §4.4 (least squares, assuming full rank), §3.13 (diagonalising a symmetric matrix); MIT Quant Bible, §4.3 (ridge regression and principal components)
---
\(X\) is an \(m \times n\) matrix of features (a list of \(m\) rows, one per observation) and \(y\) is a list of
\(m\) targets. Least squares asks for a coefficient vector \(b\) that makes \(\lVert y - Xb \rVert\) as small as
possible.

When the columns of \(X\) are independent there is exactly one such \(b\), and the normal equations
\(X^\top X b = X^\top y\) deliver it. Here they are **not** assumed independent: there may be more features than
observations, a feature may appear twice, or one may be the sum of two others. Then \(X^\top X\) is singular and
infinitely many vectors \(b\) achieve the same smallest error. Return the shortest of them.

```
min_norm_lstsq(X: list, y: list) -> list      # among all minimisers of |y - X b|, the one with the smallest |b|
```

That vector is unique for every \(X\) and \(y\), whatever the rank.

### Example
```
min_norm_lstsq([[1, 0], [1, 1], [1, 2]], [1, 0, 2])   -> [0.5, 0.5]     # independent columns: ordinary least squares
min_norm_lstsq([[1, 1], [2, 2], [3, 3]], [2, 4, 6])   -> [1.0, 1.0]     # y = 2 * feature; (2, 0) and (5, -3) fit as well
min_norm_lstsq([[3, 4]], [5])                         -> [0.6, 0.8]     # one equation, two unknowns
min_norm_lstsq([[1, 0, 1], [0, 1, 1], [1, 0, 1], [0, 1, 1]], [1, 3, 3, 5])   -> [0.0, 2.0, 2.0]
```

The last one is the dummy-variable trap: two group indicators plus an intercept. The group means are 2 and 4,
and every \(b\) with \(b_1 + b_3 = 2\) and \(b_2 + b_3 = 4\) fits equally well.

### Follow-up: ridge regression finds it in the limit
Ridge regression with penalty \(\lambda > 0\) minimises \(\lVert y - Xb \rVert^2 + \lambda \lVert b \rVert^2\) (no
intercept, every coefficient penalised). Its solution is always unique. Return its Euclidean distance from the
minimum-norm solution above.

```
ridge_limit_gap(X: list, y: list, lam: float) -> float
```

```
ridge_limit_gap([[1, 1]], [2], 1)      -> 0.471405
ridge_limit_gap([[1, 1]], [2], 0.1)    -> 0.067344
ridge_limit_gap([[1, 1]], [2], 0.01)   -> 0.007036
```

The gap shrinks in proportion to \(\lambda\): the minimum-norm solution is what ridge regression converges to
when the penalty is switched off.

### Constraints and conventions
- \(1 \le m, n \le 8\). Entries are integers or decimals with one digit after the point, at most 10 in absolute
  value. \(0.001 \le \lambda \le 5\).
- **Rank decisions.** The dependencies among the columns (and rows) of \(X\) are exact, and every non-zero
  singular value of \(X\) is at least 0.5. So whichever route you take, a quantity that decides the rank (a
  pivot of an elimination with row exchanges, an eigenvalue of \(X^\top X\) or \(X X^\top\)) is either clearly
  non-zero, 0.25 or more, or zero up to rounding, below \(10^{-10}\). Treat anything below \(10^{-9}\) as zero.
- \(X\) may be the zero matrix; the answer is then the zero vector.
- Each coefficient, and the gap, is checked to a relative tolerance of \(10^{-6}\) (absolute \(10^{-9}\) near
  zero). The expected values were computed in exact rational arithmetic.

### What the interviewer is probing
- Do you know what the set of all least-squares solutions looks like (one solution plus the null space of
  \(X\)) and which member of it is the shortest?
- Can you compute it when the normal equations are singular: by working in the row space, by a rank-revealing
  factorisation, or by diagonalising \(X^\top X\) and inverting only what can be inverted?
- Can you connect it to what you would do in practice (ridge regression, or gradient descent started at zero)?
