---
title: Regressing One Random Walk on Another
difficulty: Hard
order: 7
minutes: 45
tags: spurious regression, random walk, unit root, ols, standard error
refs: Granger, C. W. J. and Newbold, P. (1974), Spurious regressions in econometrics, Journal of Econometrics 2(2); Phillips, P. C. B. (1986), Understanding spurious regressions in econometrics, Journal of Econometrics 33(3)
---
Regress the price of one asset on the price of an unrelated one and the t-statistic is often 5 or 10. Nothing is
wrong with the arithmetic; the standard error is computed for the wrong world. Quantify that exactly.

The dependent variable is a **Gaussian random walk**, \(y_t = y_0 + e_1 + \dots + e_t\) for \(t = 1, \dots, n\), with the
\(e_t\) i.i.d. \(N(0, \sigma^2)\) and \(y_0\) any fixed number. The regressor values \(x_1, \dots, x_n\) are **given**
(fixed, list order = time order) and have nothing to do with \(y\). Fit \(y_t = a + b\,x_t + u_t\) by OLS. The true
slope is 0.

```
rw_slope_variance(xs: list, sigma: float) -> float    # Var(bhat), the truth
rw_naive_variance(xs: list, sigma: float) -> float    # E[s^2] / Sxx, what OLS reports on average
rw_variance_ratio(xs: list) -> float                  # their ratio
```

- `rw_slope_variance`: the exact variance of \(\hat b\) over the randomness in \(y\), given these \(x\).
- `rw_naive_variance`: the textbook OLS variance estimate is \(s^2/S_{xx}\) with \(s^2 = \mathrm{RSS}/(n-2)\) and
  \(S_{xx} = \sum_t (x_t - \bar x)^2\). Return its expectation \(E[s^2]/S_{xx}\) (again over \(y\), given \(x\)).
- `rw_variance_ratio`: the first divided by the second (it does not depend on \(\sigma\)).

All three return `None` when \(n < 3\) or the \(x_t\) are all equal.

### Example
```
rw_slope_variance([0, 1, 2], 1.0)    -> 0.5        # bhat = (y_3 - y_1)/2 = (e_2 + e_3)/2
rw_naive_variance([0, 1, 2], 1.0)    -> 0.16666666666666666
rw_variance_ratio([0, 1, 2])         -> 3.0
rw_variance_ratio([0, 1, 2, 3])      -> 4.25
```

For a random-walk regressor with \(n = 100\) the ratio is typically about 50 (between 10 and 120 for most paths):
the reported standard error is about 7 times too small, so an honest \(|t|\) of 1 is reported as about 7.

**Cost.** One test has \(n = 20{,}000\). The \(n \times n\) covariance matrix of \(y\) has \(4 \times 10^8\) entries;
find an \(O(n)\) way to compute \(x'\mathrm{Cov}(y)\,x\)-type quantities.

### Follow-up: both series are random walks
Now \(x\) is also a Gaussian random walk, \(x_t = x_0 + f_1 + \dots + f_t\) with \(f_t\) i.i.d. \(N(0, \sigma_x^2)\),
independent of \(y\) (whose steps have variance \(\sigma_y^2\)). With \(S_{xx} = \sum_t(x_t - \bar x)^2\) and
\(S_{xy} = \sum_t (x_t - \bar x)(y_t - \bar y)\) (so \(\hat b = S_{xy}/S_{xx}\)), return the exact

$$\big[\,E[S_{xx}],\ E[S_{xx}^2],\ E[S_{xy}^2]\,\big]$$

as functions of \(n\). They are polynomials in \(n\); you can get them as traces of products of \(n \times n\) matrices.

```
rw_moments(n: int, sigma_x: float, sigma_y: float) -> list
```

```
rw_moments(2, 1.0, 1.0)    -> [0.5, 0.75, 0.25]
rw_moments(3, 1.0, 1.0)    -> [1.3333333333333333, 4.0, 1.1111111111111112]
```

Then look at \(E[S_{xy}^2]/E[S_{xx}]^2\) as \(n\) grows. What does it say about \(\hat b\)?

### Constraints
- Part 1: \(0 \le n \le 20{,}000\), \(|x_t| \le 10^4\); \(\sigma > 0\). Constant regressors in the tests are integers.
- Follow-up: \(1 \le n \le 10^9\) (answers up to about \(10^{36}\): mind integer-to-float conversions), \(\sigma\)'s \(> 0\).
- Checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you write the slope's variance as a quadratic form in the covariance of \(y\) and use the structure
  \(\mathrm{Cov}(y_s, y_t) = \sigma^2\min(s, t)\)?
- Do you know how to take the expectation of a residual sum of squares when the errors are not i.i.d.
  (\(E[\mathrm{RSS}] = \mathrm{tr}((I - H)\,\mathrm{Cov})\))?
- Do you see why the t-statistic of a spurious regression grows like \(\sqrt n\) instead of settling down, and what
  to do about it (difference the data, or test for cointegration)?
