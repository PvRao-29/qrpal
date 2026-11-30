---
title: Estimation Error and the 1/N Benchmark
difficulty: Medium
order: 13
minutes: 25
tags: estimation error, mean-variance, shrinkage
---
Mean–variance optimisation is optimal if you know the means. You don't: you estimate them. How much does that
cost, and when is it better not to optimise at all and hold equal weights?

**Model.** Per-period excess returns \(r_t\) of \(N\) assets are i.i.d. \(N(\mu, \Sigma)\). The covariance \(\Sigma\)
(`cov`) is **known**; the means are estimated by the sample mean \(\hat\mu\) of \(T\) past periods (`n_obs`). An
investor with risk aversion \(\gamma\) values a position \(w\) (the rest in cash) by its true certainty equivalent

$$U(w) = w^\top\mu - \frac{\gamma}{2}\,w^\top\Sigma w .$$

The **plug-in** investor holds \(\hat w = \Sigma^{-1}\hat\mu/\gamma\), the optimum with \(\hat\mu\) in place of
\(\mu\). Return \(E[U(\hat w)]\), the expectation over the sample.

The **1/N** investor holds \(c\,\mathbf 1\) (equal weights) with the scale \(c\) chosen optimally, as if the mean
and variance of the equal-weighted portfolio were known. Return its utility. (This is generous to 1/N, but it
isolates the question of *which direction* to hold.)

Then return the smallest number of periods \(T\) for which the plug-in investor does strictly better than 1/N in
expectation, or `None` if no \(T\) is enough (that happens exactly when 1/N is already the optimal direction:
treat it as happening when the gap you compare against is at most \(10^{-12}\) times
\(\mu^\top\Sigma^{-1}\mu\)). It does not depend on \(\gamma\).

```
plugin_utility(mu: list, cov: list, gamma: float, n_obs: int) -> float
equal_weight_utility(mu: list, cov: list, gamma: float) -> float
breakeven_obs(mu: list, cov: list) -> int
```

All functions return `None` when `cov` is not positive definite (Cholesky: a number you are about to take the
square root of at or below \(10^{-10}\) times the largest diagonal entry).

### Example
```
mu, cov = [0.01, 0.005], [[0.0025, 0], [0, 0.0016]]      # monthly: Sharpe ratios 0.2 and 0.125
plugin_utility(mu, cov, 2, 100)      -> 0.008906
equal_weight_utility(mu, cov, 2)     -> 0.013720
breakeven_obs(mu, cov)               -> 2678
```
The investor who knew \(\mu\) would get 0.013906. With 100 months of data the plug-in gets 0.008906; equal weights
get 0.013720. It takes 2,678 months (over 200 years) before estimating the means pays off.

### Follow-up: shrink the plug-in
Hold \(k\hat w\) instead, for a constant \(k\). Return the \(k\) that maximises \(E[U(k\hat w)]\) and that maximal
expected utility. (The best \(k\) depends on the unknown \(\mu\); this is the benchmark a shrinkage rule tries to
approach.) If \(\mu = 0\) the answer is \(k = 0\) with utility 0.

```
shrunk_plugin(mu: list, cov: list, gamma: float, n_obs: int) -> list     # [k, utility]
```
```
shrunk_plugin([0.01, 0.005], [[0.0025, 0], [0, 0.0016]], 2, 100)   -> [0.735537, 0.010229]
```

### Constraints
- \(1 \le N \le 8\), \(1 \le T \le 10^7\), \(\gamma > 0\); `cov` is exactly symmetric.
- In the `breakeven_obs` tests, \(N\) divided by the gap is never within \(10^{-6}\) of an integer.
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)); `breakeven_obs` exactly.

### What the interviewer is probing
- Can you compute the expectation of a quadratic form in a normal vector (\(E[x^\top Ax] = m^\top Am + \operatorname{tr}(A\,\mathrm{Var}\,x)\))
  and see that the loss from estimating means depends only on \(N\), \(T\) and \(\gamma\)?
- Do you know why 1/N is hard to beat: the mean-estimation error grows with \(N\), and the edge of the optimal
  direction over 1/N is usually small?
- Can you show that scaling down an estimated position helps, and connect it to James–Stein shrinkage?
