---
title: R-squared from Three Correlations
difficulty: Hard
order: 6
minutes: 30
tags: r-squared, correlation matrix, positive semidefinite, suppressor
refs: MIT Quant Bible, §7.2 (the three correlations problem); Zhou, ch. 3.6 (Positive semidefinite/definite matrix); Kolter & Do, Linear Algebra Review, §3.11 (Quadratic Forms and Positive Semidefinite Matrices)
---
A response \(y\) has correlation \(r_1\) with a predictor \(x_1\) and correlation \(r_2\) with a second predictor
\(x_2\). The two predictors have correlation \(r_{12}\) with each other. You regress \(y\) on both of them
(with an intercept). What is the \(R^2\)?

```
r2_both(r1: float, r2: float, r12: float) -> float
```

This is the population \(R^2\): the fraction of \(\mathrm{Var}(y)\) explained by the best linear combination of
\(x_1\) and \(x_2\). Correlations do not depend on units, so nothing else about the variables matters.

Return `None` in two cases:
- \(|r_{12}| = 1\): the predictors are the same variable up to scale and sign, so a two-regressor fit is not
  identified.
- The three numbers cannot be the correlations of any three real random variables. That happens exactly when the
  matrix
  $$\begin{pmatrix} 1 & r_1 & r_2 \\ r_1 & 1 & r_{12} \\ r_2 & r_{12} & 1 \end{pmatrix}$$
  is not positive semidefinite.

### Example
```
r2_both(0.5, 0.5, 0.0)   -> 0.5        # independent pieces of information add up
r2_both(0.5, 0.5, 0.5)   -> 0.333333   # overlapping information
r2_both(0.5, 0.0, 0.5)   -> 0.333333   # x2 says nothing about y on its own, yet beats 0.25
r2_both(0.9, 0.8, 0.45)  -> None       # no three variables have these correlations
```

### Follow-up: you are not told \(r_{12}\)
Two signals have correlations \(r_1\) and \(r_2\) with the target, and nobody will tell you how they correlate
with each other. How low and how high can the \(R^2\) of the joint regression be?

```
r2_bounds(r1: float, r2: float) -> list      # [lowest, highest]
```

Take the infimum and the supremum of `r2_both(r1, r2, r12)` over every \(r_{12}\) for which it is defined (a
valid correlation matrix and \(|r_{12}| < 1\)). If an extreme is only approached as \(r_{12} \to \pm 1\) and
never reached, return the limiting value anyway.

```
r2_bounds(0.5, 0.5) -> [0.25, 1.0]
```

### Constraints
- Part 1: \(-1 \le r_1, r_2, r_{12} \le 1\).
- Follow-up: \(r_1\) and \(r_2\) are both non-zero and \(|r_1|, |r_2| < 1\).
- **Tolerance for validity.** Floating-point arithmetic cannot decide "exactly on the boundary", so treat the
  matrix as positive semidefinite when its determinant is at least \(-10^{-9}\). With entries in \([-1, 1]\)
  the determinant is the only condition you need to check. Tests are either on the boundary by construction,
  like \((0.6, 0.8, 0)\), or have a determinant at least \(5 \times 10^{-4}\) away from zero. The `None`
  cases for \(|r_{12}| = 1\) use exactly \(\pm 1\).
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you get \(R^2\) from the normal equations in correlation form instead of guessing \(r_1^2 + r_2^2\)?
- Do you know that three pairwise correlations are not free, and that the constraint is a determinant?
- Can you explain a suppressor: a variable that is useless alone but valuable alongside another?
- Do you see why adding a regressor can never lower \(R^2\), and what the worst and best cases look like?
