---
title: The Prior's Pull
difficulty: Easy
order: 2
minutes: 15
tags: map estimate, bayesian, maximum likelihood, shrinkage, bias-variance
---
You observe \(x_1, \dots, x_n\), independent draws from \(N(\mu, \sigma^2)\) with \(\sigma^2\) **known**. The
maximum-likelihood estimate of \(\mu\) is \(\bar x\). Now put a prior on \(\mu\): \(\mu \sim N(m_0, \tau^2)\).

The **MAP** (maximum a posteriori) estimate is the value of \(\mu\) that maximises the posterior density,
likelihood times prior. Return it.

```
map_normal(xs: list, sigma2: float, m0: float, tau2: float) -> float
```

With no observations the posterior is the prior: return `m0`.

### Example
```
map_normal([1, 2, 3], 1, 0, 1)   -> 1.5
map_normal([4], 4, 0, 4)         -> 2.0      # the prior is worth exactly one observation
map_normal([], 2.0, 0.7, 1.0)    -> 0.7
```

### Follow-up: what the prior costs and buys, and a different prior
**(a)** Treat the MAP as an ordinary estimator of a fixed true mean \(\mu\), computed from \(n\) observations
drawn from \(N(\mu, \sigma^2)\). Return its bias, variance and mean squared error over repeated samples.

```
map_risk(mu: float, n: int, sigma2: float, m0: float, tau2: float) -> list   # [bias, variance, mse]
```

```
map_risk(1.0, 1, 1.0, 0.0, 1.0) -> [-0.5, 0.25, 0.5]     # the MLE's MSE here is 1
```

**(b)** Replace the normal prior by a **Laplace** prior centred at \(m_0\) with scale \(b\), density
\(\frac{1}{2b}e^{-|\mu - m_0|/b}\). Return the MAP. (With no observations, return `m0`.)

```
map_laplace(xs: list, sigma2: float, m0: float, b: float) -> float
```

```
map_laplace([1, 2, 3], 1, 0, 1) -> 1.6666667
map_laplace([0.1], 1.0, 0.0, 1.0) -> 0.0
```

### Constraints
- Up to 500 observations; \(\sigma^2\), \(\tau^2\) and \(b\) are between \(10^{-100}\) and \(10^{100}\), so some
  priors are effectively flat and some effectively a point mass. \(n \ge 1\) in `map_risk`.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) near zero).

### What the interviewer is probing
- Can you write the log posterior and find its peak, and read the answer as a precision-weighted average?
- Do you see the MLE as the flat-prior limit, and the prior as a number of pseudo-observations?
- Can you say when shrinking helps (bias against variance), and why a Laplace prior sets small effects to
  exactly zero, as the lasso does?
