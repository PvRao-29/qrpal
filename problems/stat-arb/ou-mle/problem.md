---
title: OU by Maximum Likelihood
difficulty: Medium
order: 8
minutes: 25
tags: ornstein-uhlenbeck, maximum likelihood, ar(1)
---
A spread follows the Ornstein-Uhlenbeck process

$$dX_t = \kappa(\mu - X_t)\,dt + \sigma\,dW_t, \qquad \kappa > 0,\ \sigma > 0,$$

and you observe it every \(\Delta t\): \(x_0, x_1, \dots, x_{n-1}\). Estimate \((\mu, \kappa, \sigma)\) by **maximum
likelihood**, using the **exact** transition density of the process over one step (not an Euler approximation),
conditional on the first observation \(x_0\).

```
ou_mle(xs: list, dt: float) -> list                                     # [mu, kappa, sigma]
ou_loglik(xs: list, dt: float, mu: float, kappa: float, sigma: float) -> float
```

- `ou_loglik`: the exact log-likelihood \(\sum_{t=1}^{n-1}\log f(x_t \mid x_{t-1})\), with natural logarithms and the
  full normal density (including its \(2\pi\)), for the given parameters.
- `ou_mle`: the parameters that maximise it. Return `None` if \(n < 3\), if \(x_0, \dots, x_{n-2}\) are all equal, or if
  the likelihood has no maximiser with \(\kappa > 0\) and \(\sigma > 0\): the fitted one-step autoregression coefficient
  is not strictly between 0 and 1, or the path is fitted with no error at all.

You need to work out the transition density first: given \(X_{t-1}\), what are the mean and variance of \(X_t\)?

### Example
```
ou_mle([1, 2, 2, 3], 1)                       -> [3.0, 0.6931471805599453, 0.5550364074384652]
ou_loglik([1, 2, 2, 3], 1, 3.0, 0.6931471805599453, 0.5550364074384652)
                                              -> -1.5691763957719356
```

Here the autoregression is \(x_t = 1.5 + 0.5\,x_{t-1}\) with residuals \(0, -0.5, 0.5\), so \(\mu = 3\), \(\kappa = \ln 2\) and
\(\sigma = \tfrac23\sqrt{\ln 2}\).

### Follow-up: a known mean
A spread built to have mean zero (or any known \(\mu\)) has one parameter fewer. Return the maximum likelihood
\([\kappa, \sigma]\) with \(\mu\) fixed at the given value, `None` in the same situations.

```
ou_mle_known_mean(xs: list, dt: float, mu: float) -> list

ou_mle_known_mean([4, 2, 2, 1], 1, 0.0)   -> [0.5389965007326869, 0.6737149175212641]
```

### Constraints
- \(n \le 2000\), \(|x_t| \le 100\) with at most 4 decimals, \(0 < \Delta t \le 1\). Some hidden paths have
  \(\kappa\Delta t\) near 2, others a one-step coefficient near 0.998.
- `ou_loglik` is called with \(\kappa > 0\), \(\sigma > 0\). Checked to a relative tolerance of \(10^{-9}\) (absolute
  \(10^{-12}\)).

### What the interviewer is probing
- Can you derive the exact OU transition (mean \(\mu + (x - \mu)e^{-\kappa\Delta t}\), variance
  \(\sigma^2(1 - e^{-2\kappa\Delta t})/(2\kappa)\)) and see that the likelihood is that of a Gaussian AR(1)?
- Do you use invariance of the MLE to get \((\mu, \kappa, \sigma)\) from the AR(1) fit, with the variance divisor
  \(m\) (the MLE), not \(m - 2\)?
- Do you know when the Euler approximation is acceptable (\(\kappa\Delta t\) small) and what it gets wrong otherwise?
