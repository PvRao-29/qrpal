---
title: A Factor Model from PCA
difficulty: Hard
order: 8
minutes: 45
tags: factor model, pca, woodbury, eigenvalues
refs: Max Dama on Automated Trading, §6.2 (estimating and regularising the covariance matrix); Kolter & Do, Linear Algebra Review, §3.12–3.13 (eigen-decomposition of symmetric matrices); MIT Quant Bible, §4.3 (principal components)
---
With hundreds of assets, nobody inverts a sample covariance matrix. A **statistical factor model** keeps the
few directions that explain most of the variance and treats the rest as independent noise per asset:

1. Decompose the sample covariance \(S = \sum_i \lambda_i\, q_i q_i^\top\), \(\lambda_1 \ge \dots \ge \lambda_N\),
   \(q_i\) orthonormal.
2. **Factor part**: the top \(k\) components, \(B = \sum_{i \le k} \lambda_i\, q_i q_i^\top\).
3. **Specific variances**: \(D = \operatorname{diag}(S - B)\), a diagonal matrix with
   \(D_{jj} = S_{jj} - B_{jj}\).
4. The model covariance is \(F = B + D\).

Return \(F\), and its inverse \(F^{-1}\) (the precision matrix, which is what optimisers use). Compute the inverse
with the **Woodbury identity**, so that the only system you solve is \(k \times k\):

$$(D + U C U^\top)^{-1} = D^{-1} - D^{-1}U\,(C^{-1} + U^\top D^{-1} U)^{-1}\,U^\top D^{-1}.$$

```
pca_factor_cov(S: list, k: int) -> list
pca_factor_precision(S: list, k: int) -> list      # None if some specific variance is zero
```

Conventions:
- \(k = 0\) means no factors: \(F = \operatorname{diag}(S)\).
- The eigenvectors are not unique (signs, and any basis inside a repeated eigenvalue). The tests always have a
  gap between \(\lambda_k\) and \(\lambda_{k+1}\), and then \(F\) is unique. Show why.
- A specific variance can be zero (an asset that is itself one of the components). Then \(F\) is singular:
  return `None` from `pca_factor_precision` when some \(D_{jj} \le 10^{-12} \max_i S_{ii}\).

### Example
```
S = [[1, 0.3, 0.3, 0.3], [0.3, 1, 0.3, 0.3], [0.3, 0.3, 1, 0.3], [0.3, 0.3, 0.3, 1]]
pca_factor_cov(S, 1)        -> every off-diagonal 0.475, diagonal 1     # lambda_1 = 1.9 on (1,1,1,1)/2
pca_factor_precision(S, 1)  -> diagonal 1.531664, off-diagonal -0.373098

pca_factor_cov([[4, 0, 0], [0, 2, 0], [0, 0, 1]], 1)        -> the same matrix
pca_factor_precision([[4, 0, 0], [0, 2, 0], [0, 0, 1]], 1)  -> None      # asset 1 is the factor
```

Notice that the one-factor model says the correlations are 0.475, not 0.3: it pushes the variance of the
leftover components into the off-diagonal. That bias is the price of a structured model.

### Follow-up: the log-determinant
A Gaussian likelihood needs \(\log\det F\). Return it using the **matrix determinant lemma**,
\(\det(D + UCU^\top) = \det D\,\det C\,\det(C^{-1} + U^\top D^{-1} U)\), again with only a \(k \times k\)
determinant. Same `None` rule.

```
pca_factor_logdet(S: list, k: int) -> float
pca_factor_logdet(S, 1)    -> -1.047240           # the 4 x 4 matrix above
```

### Constraints
- \(1 \le N \le 10\), \(0 \le k < N\). \(S\) is symmetric positive semidefinite (sample covariances, possibly
  singular when there are fewer days than assets).
- In the tests \(\lambda_k - \lambda_{k+1} \ge 0.02\,\lambda_1\), \(\lambda_k > 0\), and every specific variance is
  either zero up to rounding or at least \(10^{-5}\max_i S_{ii}\).
- Every entry, and the log-determinant, is checked to a relative tolerance of \(10^{-8}\) (absolute \(10^{-10}\)).

### What the interviewer is probing
- Can you build a factor model from an eigen-decomposition and say what it keeps and what it throws away?
- Do you know Woodbury and the determinant lemma, and why they turn an \(O(N^3)\) problem into \(O(Nk^2)\)?
- Do you see that \(F\) is unique despite the ambiguity of eigenvectors, and what goes wrong when a specific
  variance is zero or tiny?
