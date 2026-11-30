---
title: Matching Moments
difficulty: Easy
order: 1
minutes: 10
tags: method of moments, estimation, distributions
---
The **method of moments** fits a model by making it agree with the data on its first few moments: write the
model's mean and variance in terms of its parameters, set them equal to the sample's mean and variance, and solve.

A gamma distribution with **shape** \(k > 0\) and **scale** \(\theta > 0\) has

$$E[X] = k\theta, \qquad \mathrm{Var}(X) = k\theta^2.$$

Given a sample, return \([\hat k, \hat\theta]\) by the method of moments. Use the sample mean
\(m = \frac1n\sum x_i\) and the sample variance that **divides by \(n\)**, \(v = \frac1n\sum (x_i - m)^2\).

```
gamma_moments(xs: list) -> list        # [shape, scale]
```

Return `None` when there are fewer than two observations or all observations are equal.

### Example
```
gamma_moments([1, 2, 3, 4])   -> [5.0, 0.5]        # m = 2.5, v = 1.25
gamma_moments([2, 4])         -> [9.0, 0.3333333]  # m = 3, v = 1
gamma_moments([3.7])          -> None
```

### Follow-up: a beta on [0, 1]
A beta distribution with parameters \(a, b > 0\) has mean \(\mu = \frac{a}{a+b}\) and variance
\(\frac{\mu(1-\mu)}{a+b+1}\). Fit it to a sample of numbers in \([0, 1]\) by the method of moments (again with
the variance that divides by \(n\)) and return \([\hat a, \hat b]\). Return `None` when there are fewer than two
observations, all are equal, or no beta distribution has the sample's mean and variance.

```
beta_moments(xs: list) -> list         # [alpha, beta]
```

```
beta_moments([0.25, 0.75])     -> [1.5, 1.5]
beta_moments([0, 1, 1, 0])     -> None
```

### Constraints
- Up to 2000 observations. Gamma data are positive, between \(10^{-100}\) and \(10^{100}\); beta data lie in
  \([0, 1]\).
- Some samples have a mean that is huge compared with their spread (values near \(10^8\) that differ by 1,
  prices near 5000 that differ by cents). Compute the variance so that it survives that.
- Answers are checked to a relative tolerance of \(10^{-9}\). In the beta tests, a sample whose variance is
  within \(10^{-9}\) of the largest possible one is one where the two are exactly equal.

### What the interviewer is probing
- Can you turn "match the moments" into two equations and solve them in your head?
- Do you know which parameterisation you are in (scale or rate), and what the answer does when the data are
  rescaled?
- Do you compute a variance in a way that does not cancel catastrophically, and do you notice when the
  moment equations have no valid solution?
