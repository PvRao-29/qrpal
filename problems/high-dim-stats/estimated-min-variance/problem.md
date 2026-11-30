---
title: The Price of an Estimated Covariance
difficulty: Medium
order: 6
minutes: 25
tags: estimation error, wishart, portfolio
refs: Max Dama on Automated Trading, §6.2 (estimating and regularising the covariance matrix); Zhou, ch. 6.4 (Portfolio optimization)
---
The global minimum-variance portfolio is \(w^* = \Sigma^{-1}\mathbf 1 / (\mathbf 1^\top \Sigma^{-1} \mathbf 1)\),
with variance \(\sigma^2_{\min} = 1/(\mathbf 1^\top\Sigma^{-1}\mathbf 1)\) (see *Minimum-Variance Portfolio*).
You never know \(\Sigma\). You estimate it from \(T\) days and plug it in:

$$\hat w = \frac{S^{-1}\mathbf 1}{\mathbf 1^\top S^{-1}\mathbf 1}, \qquad S = \frac{1}{T - 1}\sum_{t=1}^{T}(r_t - \bar r)(r_t - \bar r)^\top .$$

Assume the daily returns \(r_t\) of the \(N\) assets are independent \(N(\mu, \Sigma)\) with \(\Sigma\) positive
definite. Two numbers measure what estimation costs:

- **Out of sample**: the true variance of the portfolio you hold, \(\hat w^\top \Sigma \hat w\), which is never below
  \(\sigma^2_{\min}\).
- **In sample**: the variance you report, \(\hat w^\top S \hat w\).

Return their expectations divided by \(\sigma^2_{\min}\). Both are functions of \(N\) and \(T\) only; part of
the problem is to see why.

```
oos_variance_ratio(n_assets: int, n_obs: int) -> float     # E[w' Sigma w] / sigma2_min
in_sample_ratio(n_assets: int, n_obs: int) -> float        # E[w' S w] / sigma2_min
```

Conventions:
- `oos_variance_ratio` returns `None` when the expectation is infinite or \(S\) is singular (with probability
  one); for a single asset, \(\hat w = 1\) and the ratio is 1 whenever \(T \ge 2\).
- `in_sample_ratio` returns `None` when \(S\) is singular, or when \(T < 2\) (no sample covariance).

The facts you need about the Wishart distribution: if \(A \sim W_k(n, I)\) then \(E[A^{-1}] = I/(n - k - 1)\) for
\(n > k + 1\); the Schur complement of a block of \(A\) is again Wishart; and \((n-1)S \sim W_N(n - 1, \Sigma)\)
when the mean is estimated, because one degree of freedom goes to \(\bar r\).

### Example
```
oos_variance_ratio(2, 10)      -> 1.142857     # two assets, ten days: 14% more variance than the optimum
oos_variance_ratio(100, 252)   -> 1.655629     # 100 stocks, one year of daily data: 66% more
in_sample_ratio(100, 252)      -> 0.605578     # and you believe it is 39% less
oos_variance_ratio(10, 11)     -> None
```

### Follow-up: two refinements
**(a)** If the mean is **known** (\(S = \frac1T\sum_t (r_t - \mu)(r_t - \mu)^\top\)), how does the out-of-sample
ratio change? **(b)** Given the true covariance, return the expected true variance of the plug-in portfolio itself
(`None` if `cov` is not positive definite, by the Cholesky test of *Minimum-Variance Portfolio*: a pivot below
\(10^{-12}\), or if the ratio is `None`).

```
oos_variance_ratio_known_mean(n_assets: int, n_obs: int) -> float
expected_oos_variance(cov: list, n_obs: int) -> float
```

```
oos_variance_ratio_known_mean(2, 10)           -> 1.125
expected_oos_variance([[1, 0], [0, 4]], 10)    -> 0.914286        # 0.8 * 8/7
```

### Constraints
- \(1 \le N \le 200\), \(1 \le T \le 10^6\). The boundary cases (\(T = N\), \(T = N + 1\), \(T = N + 2\)) are tested.
- `cov` in the follow-up is at most \(8 \times 8\) and exactly symmetric.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you reduce a question about an estimated portfolio to a property of a Wishart matrix by whitening and
  rotational invariance?
- Do you see the two-sided damage: the optimised portfolio is riskier than optimal **and** looks safer than it is?
- Do you know how many observations per asset it takes before the plug-in is safe, and what people do instead
  (shrinkage, factor models, constraints)?
