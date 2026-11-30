---
title: Buying Degrees of Freedom
difficulty: Medium
order: 3
minutes: 20
tags: ridge, effective degrees of freedom, singular values, root finding
refs: MIT Quant Bible, §4.3 (ridge regression and principal components); Kolter & Do, Linear Algebra Review, §3.12 (eigenvalues and eigenvectors) and §4.4 (least squares)
---
Ridge regression with penalty \(\lambda \ge 0\) (sum of squares, no intercept, nothing standardised) fits
\(\hat y = H_\lambda y\) with \(H_\lambda = X(X^\top X + \lambda I)^{-1}X^\top\). Its **effective degrees of
freedom** are \(\mathrm{df}(\lambda) = \operatorname{trace} H_\lambda\): \(p\) for least squares with full column
rank, falling to 0 as \(\lambda \to \infty\). (*Ridge Regression by Hand* asks for this trace from \(X\); here
you work from the spectrum, and then run it backwards.)

When \(p\) is close to \(n\), or above it, "how many parameters am I really fitting?" has no good answer in
column counts. Researchers instead fix the **budget**: "fit with 5 effective degrees of freedom", and choose
\(\lambda\) to match. That needs \(\lambda\) as a function of the budget.

**Part 1.** Given the singular values \(d_1, \dots, d_k \ge 0\) of \(X\) (zeros allowed), return
\(\mathrm{df}(\lambda)\). Derive it in terms of the \(d_j\) first: the matrix \(X\) itself is not given.

**Part 2.** Given the singular values and a target, return the \(\lambda \ge 0\) with
\(\mathrm{df}(\lambda) = \texttt{target}\). Let \(r\) be the number of non-zero singular values (the rank).
- If \(\texttt{target} = r\), return `0.0` (no penalty).
- If \(0 < \texttt{target} < r\), there is exactly one such \(\lambda > 0\). Prove that before you search for it.
- Otherwise (\(\texttt{target} \le 0\) or \(\texttt{target} > r\)) return `None`: zero degrees of freedom would
  need an infinite penalty, and no penalty buys more than \(r\).

```
ridge_df(singular_values: list, lam: float) -> float
ridge_lambda_for_df(singular_values: list, target: float) -> float
```

### Example
```
ridge_df([3, 2, 1], 0)              -> 3.0
ridge_df([1, 1, 1, 1], 1)           -> 2.0
ridge_df([3, 1], 3)                 -> 1.0        # 9/12 + 1/4
ridge_lambda_for_df([3, 1], 1)      -> 3.0
ridge_lambda_for_df([2, 0, 0], 0.5) -> 4.0        # the zero directions never count
ridge_lambda_for_df([3, 2, 0], 2.5) -> None       # the rank is 2
ridge_lambda_for_df([0.5, 7, 0.01, 2.2, 1], 1e-6) -> 55090055.97
```

### Follow-up: from the design matrix
Now you get \(X\) itself (\(n\) rows of \(p\) numbers; \(p\) may be larger than \(n\)). Return the \(\lambda\) for
the target, with the same conventions, and with the rank \(r\) counted from the eigenvalues of \(X^\top X\):
an eigenvalue below \(10^{-10}\) times the largest one counts as zero. The standard library has no SVD; the
eigenvalues of whichever of \(X^\top X\) (\(p \times p\)) and \(XX^\top\) (\(n \times n\)) is smaller give you
the \(d_j^2\). Why do both have the same non-zero eigenvalues?

```
ridge_lambda_for_df_design(X: list, target: float) -> float
```

```
ridge_lambda_for_df_design([[1, 1], [2, 2], [3, 3]], 0.5)   -> 28.0     # one direction, d^2 = 28
ridge_lambda_for_df_design([[1, 1], [2, 2], [3, 3]], 1.5)   -> None     # rank 1
```

### Constraints
- Parts 1 and 2: 1 to 12 singular values in \([0, 10^3]\); \(0 \le \lambda \le 10^{12}\). The answer \(\lambda\)
  can be as large as \(10^{8}\) (tiny targets) or as small as \(10^{-6}\) (targets just below the rank).
- Follow-up: \(1 \le n, p \le 8\), entries of absolute value at most 10. Rank deficiency in the tests is exact
  (a repeated column or a column that is a sum of others), so the eigenvalue rule is never borderline.
- Answers are checked to a relative tolerance of \(10^{-9}\): iterate to convergence, not for a fixed few steps.

### What the interviewer is probing
- Can you diagonalise the hat matrix with the SVD and read off how ridge shrinks each principal direction?
- Do you prove the inverse is well defined (monotone, and convex, so Newton from \(\lambda = 0\) cannot
  overshoot) before reaching for a solver?
- Do you know why \(\mathrm{df}\) never exceeds \(\min(n, p)\), whatever \(p\) is, and what that means for
  "more parameters than observations"?
