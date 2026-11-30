---
title: How Many Observations Is That, Really?
difficulty: Easy
order: 1
minutes: 12
tags: effective sample size, ar(1), autocovariance, standard error
---
A signal sampled every minute gives you 10,000 observations a week, but neighbouring values are nearly the same
number. How many *independent* observations is that worth when you estimate its mean?

Model the series as a **stationary AR(1)**,

$$x_t - \mu = \phi\,(x_{t-1} - \mu) + \varepsilon_t, \qquad |\phi| < 1,$$

with the shocks \(\varepsilon_t\) uncorrelated, mean 0 and variance \(\sigma^2\), and the process already in its
stationary regime (so every \(x_t\) has the same variance \(\gamma_0\) and \(\mathrm{Corr}(x_s, x_t) = \phi^{|s-t|}\)).
You observe \(n\) consecutive values \(x_1, \dots, x_n\) and compute \(\bar x = \frac1n\sum_t x_t\).

```
mean_variance_ar1(phi: float, sigma: float, n: int) -> float      # exact Var(xbar)
effective_sample_size(phi: float, n: int) -> float               # n_eff
```

- `mean_variance_ar1`: the exact variance of \(\bar x\) for this \(n\) (not a large-\(n\) approximation).
- `effective_sample_size`: the number \(n_{\text{eff}}\) of **independent** draws from the same stationary
  distribution whose mean would have the same variance: \(\gamma_0 / n_{\text{eff}} = \mathrm{Var}(\bar x)\). It does
  not depend on \(\sigma\), and it need not be an integer.

### Example
```
mean_variance_ar1(0.0, 2.0, 10)     -> 0.4                 # white noise: sigma^2 / n
mean_variance_ar1(0.5, 1.0, 2)      -> 1.0
effective_sample_size(0.5, 2)       -> 1.3333333333333333  # two observations worth 4/3
effective_sample_size(0.5, 3)       -> 1.6363636           # 18/11
effective_sample_size(-0.5, 2)      -> 4.0                 # negative dependence: worth more than n
effective_sample_size(0.3, 252)     -> 136.04826862539346
```

For \(n = 2\) and \(\phi = 0.5\): \(\gamma_0 = 4/3\) and \(\mathrm{Var}(\bar x) = \frac14(\gamma_0 + \gamma_0 + 2\cdot 0.5\,\gamma_0) = 1\).

### Follow-up: the long run, and what the i.i.d. formula tells you
**(a)** Return \(\lim_{n\to\infty} n_{\text{eff}}/n\), the fraction of each observation that is "new information".

**(b)** Someone ignores the dependence: they estimate the variance with
\(s^2 = \frac{1}{n-1}\sum_t (x_t - \bar x)^2\) and report the standard error \(s/\sqrt n\). Return

$$\sqrt{\frac{\mathrm{Var}(\bar x)}{E[s^2]/n}},$$

the factor by which the true standard error exceeds the one the i.i.d. formula reports on average (so the factor
by which their t-statistics are too large). Return `None` for \(n = 1\). Note that \(s^2\) itself is biased here.

```
ess_ratio_limit(phi: float) -> float
naive_se_ratio(phi: float, n: int) -> float
```

```
ess_ratio_limit(0.5)        -> 0.3333333333333333
naive_se_ratio(0.0, 30)     -> 1.0
naive_se_ratio(0.5, 2)      -> 1.7320508075688772     # sqrt(3)
naive_se_ratio(0.2, 252)    -> 1.2249465485023854
```

### Constraints
- \(-1 < \phi < 1\), with \(1 - |\phi| \ge 10^{-8}\); \(\sigma > 0\); \(1 \le n \le 10^{12}\) (an integer).
- **Tested regimes.** \(n\) up to \(10^{12}\) (a loop over lags will not finish); \(\phi\) within \(10^{-8}\) of
  \(+1\) or \(-1\) with \(n \le 10\); \(\phi\) close to 1 with \(n(1 - \phi)\) around 1. Whenever \(\phi > 0.999\),
  \(n \le 10^6\).
- Answers are checked to a relative tolerance of \(10^{-9}\). Near \(\phi = 1\) a closed form with \((1-\phi)^2\)
  in a denominator loses most of its digits; so does computing \(n - (\text{something close to } n)\).

### What the interviewer is probing
- Can you write the variance of a mean as a double sum of covariances and count the pairs at each lag?
- Do you know the large-\(n\) answer, \((1 - \phi)/(1 + \phi)\), well enough to say "\(\phi = 0.9\) means 1 in 19"?
- Do you see that the usual \(s^2\) is also biased under dependence, so the i.i.d. standard error is wrong twice?
- Can you get every regime right numerically, including the near-unit-root one?
