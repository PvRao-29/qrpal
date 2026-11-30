---
title: Residuals from Statistical Factors
difficulty: Medium
order: 10
minutes: 30
tags: pca, statistical factors, s-score, mean reversion
---
Instead of naming the factors (market, sectors, value), take them from the data: the principal components of the
correlation matrix of returns. Whatever a stock does beyond its exposure to the top few components is its
**residual**, and a residual that has drifted far from its usual level is a mean-reversion trade. This is the
skeleton of the PCA approach to statistical arbitrage (in the style of Avellaneda and Lee).

`returns[t][i]` is the return of stock \(i\) on day \(t\): \(T\) rows, \(N\) stocks.

1. Standardise each stock: \(Z_{ti} = (r_{ti} - \bar r_i)/s_i\) with the **sample** standard deviation \(s_i\) (divisor
   \(T-1\)). The correlation matrix is \(C = Z^\top Z/(T-1)\).
2. Take the eigenvectors \(v_1, \dots, v_k\) of \(C\) for its \(k\) largest eigenvalues.
3. **Eigenportfolio** \(j\) holds \(v_{ji}/s_i\) in stock \(i\); its return is \(F_{tj} = \sum_i v_{ji}\,r_{ti}/s_i\).
4. Regress each stock's returns on \((1, F_{t1}, \dots, F_{tk})\) by OLS over the \(T\) days. The residuals
   \(\varepsilon_{ti}\) are the answer.

```
pca_residuals(returns: list, k: int) -> list      # T x N, same layout as returns
```

\(k = 0\) means a regression on the intercept alone. Eigenvectors are only defined up to sign, and you must decide
whether that matters.

### Example
```
SMALL = [[0.010, 0.012, -0.004], [-0.006, -0.010, 0.002], [0.004, 0.006, 0.010],
         [0.000, -0.002, -0.006], [-0.008, -0.004, 0.004], [0.012, 0.010, -0.002]]
pca_residuals(SMALL, 0)[0]   -> [0.008, 0.01, -0.004666666666666667]      # demeaned
pca_residuals(SMALL, 1)[0]   -> [-0.0014006204056457444, 0.00041193956090385814, -0.0016456683364731335]
pca_residuals(SMALL, 3)[0]   -> [0.0, 0.0, 0.0]                           # up to rounding
```

### Follow-up: s-scores
For stock \(i\), let \(X_t = \sum_{s \le t}\varepsilon_{si}\) be its cumulative residual (\(t = 0, \dots, T-1\)) and fit
\(X_t = a + b\,X_{t-1} + \zeta_t\) by OLS over the \(T - 1\) consecutive pairs. Read it as an OU process: equilibrium
\(m = a/(1-b)\), equilibrium standard deviation \(\sigma_{eq} = \sqrt{\mathrm{Var}(\zeta)/(1 - b^2)}\) with
\(\mathrm{Var}(\zeta) = \mathrm{RSS}/(T-1)\). The **s-score** is \(s = (X_{T-1} - m)/\sigma_{eq}\).

```
s_scores(returns: list, k: int) -> list     # one per stock
```

An entry is `None` if \(b\) is not strictly between 0 and 1, if the AR fit is perfect or undefined, or if the stock has
no residual at all (its residual sum of squares is below \(10^{-20}\) times the sum of squares of its demeaned returns).

```
s_scores([[-2], [-2], [-2], [2], [2], [2]], 0)   -> [1.1818736805705583]      # X = -2, -4, -6, -4, -2, 0
s_scores(SMALL, 1)                               -> [-0.29724698445949, None, None]
```

### Constraints
- \(T \le 250\), \(1 \le N \le 12\), \(0 \le k \le N\), returns with at most 6 decimals, no constant stock.
- Every test has a clear gap between the \(k\)-th and \((k+1)\)-th eigenvalues, so the top-\(k\) space is well defined.
- Checked to a relative tolerance of \(10^{-7}\) (absolute \(10^{-10}\)).

### What the interviewer is probing
- Can you go from a return panel to a correlation matrix, an eigen-decomposition and factor returns, with the
  standardisation and the inverse-volatility weights in the right places?
- Do you see that the residuals depend only on the span of the factors, so eigenvector signs (and rotations within
  the top space) do not matter?
- Can you turn a residual into a mean-reversion signal, and do you notice that the cumulative residual ends at zero
  when the regression has an intercept?
