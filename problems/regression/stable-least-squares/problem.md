---
title: Least Squares That Survives Collinearity
difficulty: Hard
order: 12
minutes: 45
tags: qr decomposition, conditioning, numerical stability
refs: Zhou, ch. 3.6 (QR decomposition); Kolter & Do, Linear Algebra Review, §3.8 (Orthogonal Matrices) and §4.4 (Least Squares); Bester, Interview Primer, ch. 3.1.4 (Parameter estimation: inverting the matrix under multicollinearity); MIT Quant Bible, §4.3 (Multivariate Regression from Univariate: successive orthogonalisation)
---
Solve the least-squares problem

$$\hat b = \arg\min_b \lVert y - Xb \rVert_2$$

for an \(n \times p\) design `X` (a list of \(n\) rows) and a response `y`. **No intercept is added**: use `X`
exactly as given. Return the \(p\) coefficients.

```
lstsq(X: list, y: list) -> list
```

The catch is the data. Several designs are nearly collinear: two signals that agree to seven digits, a
regressor that barely moves next to an intercept, powers of a raw calendar year. On paper
\(\hat b = (X^\top X)^{-1} X^\top y\) is still the answer. In double precision it is not: forming \(X^\top X\)
**squares the condition number**, and a solution through the normal equations comes back with two to four
correct digits where six are required. Your method must never form \(X^\top X\).

**Condition number.** \(\kappa(X) = \sigma_{\max}/\sigma_{\min}\) is the largest value of \(\lVert Xv \rVert\) over
unit vectors \(v\) divided by the smallest. Solving a problem with condition number \(\kappa\) in floating point
loses about \(\log_{10}\kappa\) of the 16 digits a double carries.

**A route that works.** Write \(X = QR\), where the \(p\) columns of \(Q\) are orthonormal and \(R\) is
\(p \times p\) upper triangular. Then the normal equations collapse to the triangular system

$$R\,\hat b = Q^\top y,$$

solved from the last row up, and \(\kappa(R) = \kappa(X)\), not its square. You can build the factorisation
by orthogonalising the columns one at a time, each column minus its projection on the ones before it
(regression anatomy, column by column), or with reflections that zero out a column below the diagonal
(Householder). Two warnings, because rounding punishes the careless version of the first:

- subtract the projections **one at a time from the running remainder**, never all computed from the original
  column;
- treat `y` as one more column and orthogonalise it along with the others, rather than multiplying a finished
  \(Q^\top\) into it. The computed \(Q\) is not orthogonal to full precision.

### Example
```
lstsq([[1, 0], [1, 1], [1, 2]], [1, 2, 4]) -> [0.833333, 1.5]

X = [[1.0, 1.0], [1.0, 1.0000001], [1.0, 1.0000003], [1.0, 1.0000006]]
y = [5.0, 5.0000002, 5.0000006, 5.0000012]
lstsq(X, y) -> [3.0, 2.0]          # y = 3 + 2 x
```
For the second design \(\kappa(X) \approx 8.7 \times 10^{6}\). The normal equations in floats return about
\([2.983,\ 2.017]\).

### Follow-up: how ill-conditioned is it?
\(\kappa(X)\) itself needs singular values. A relative that needs only your triangular factor is the
**Frobenius condition number**

$$\kappa_F(X) = \lVert X \rVert_F\, \lVert X^{+} \rVert_F = \sqrt{\Big(\sum_{i,j} X_{ij}^2\Big)\cdot \mathrm{tr}\big((X^\top X)^{-1}\big)},$$

where \(\lVert\cdot\rVert_F\) is the square root of the sum of squared entries and
\(X^{+} = (X^\top X)^{-1} X^\top\). It always satisfies \(\kappa(X) \le \kappa_F(X) \le p\,\kappa(X)\). Return it.

```
condition_estimate(X: list) -> float
```

```
condition_estimate([[1, 0], [0, 1], [0, 0]]) -> 2.0          # orthonormal columns give p, the smallest possible value
condition_estimate([[3, 0], [0, 4]])         -> 2.083333     # 25/12
condition_estimate(X)                        -> 8728717.79   # the second design above
```

The same trap is set: inverting \(X^\top X\) in floats gets the trace wrong on the ill-conditioned designs. Get
\(\mathrm{tr}\big((X^\top X)^{-1}\big)\) from \(R\).

### Constraints
- \(1 \le p \le 6\), \(p \le n \le 200\). `X` always has full column rank, so the answer is unique and there is no
  `None` case.
- Use ordinary floats. Expected values were computed in exact rational arithmetic from the inputs exactly as
  given (as binary doubles), so they are the true least-squares solution, not the output of some float method.
  Doing the same with `fractions` would pass, but is not the point and does not scale.
- Every coefficient is checked to a relative tolerance of \(10^{-6}\), and no coefficient is close to zero. The
  ill-conditioned designs have \(\kappa(X)\) between \(2 \times 10^6\) and \(7 \times 10^7\) once their columns are
  put on a common scale, and `y` close to the column space; a sound orthogonalisation is accurate to about
  \(10^{-9}\) on all of them.
- The follow-up tests have \(\kappa_F(X) < 10^8\) and are checked to a relative tolerance of \(10^{-6}\).

### What the interviewer is probing
- Do you know that \((X^\top X)^{-1} X^\top y\) is a formula, not an algorithm, and why \(\kappa(X^\top X) = \kappa(X)^2\)?
- Can you turn "project onto the columns" into an orthogonalisation that is stable in floating point, and say
  which variants are not?
- Do you know where ill-conditioning comes from in practice (uncentred polynomial terms, near-duplicate
  signals, level variables next to an intercept) and the cheap fixes that come before any algorithm?
- Can you connect the numerical problem to the statistical one: the directions that are hard to compute are
  the ones with enormous standard errors?
