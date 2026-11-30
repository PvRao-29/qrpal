---
title: Still Alive at the End
difficulty: Hard
order: 14
minutes: 50
tags: censoring, maximum likelihood, newton's method, observed information, standard errors
refs: Bester, Interview Primer, ch. 3.1.6 (Likelihood)
---
You record lifetimes (how long a limit order rested before it filled, say), but some units are still alive when you
stop watching. Unit \(i\) has a time `times[i]` and a flag `observed[i]`: 1 if it failed at that time, 0 if it was
**censored** there (still alive). Censoring is independent of the lifetimes. A failure contributes the density
\(f(t_i)\) to the likelihood; a censored unit contributes the survival probability \(S(t_i) = P(T > t_i)\).

**Part 1.** Lifetimes are exponential with rate \(r\): \(f(t) = re^{-rt}\), \(S(t) = e^{-rt}\). Return the
maximum-likelihood rate and its standard error from the **observed information** (minus the second derivative of
the log-likelihood at the maximum). Return `None` if no unit failed.

```
exponential_censored(times: list, observed: list) -> list      # [rate, se]
```

**Part 2.** Lifetimes are **Weibull** with shape \(k > 0\) and scale \(\lambda > 0\):
\(S(t) = e^{-(t/\lambda)^k}\), \(f(t) = \frac{k}{\lambda}\big(\frac t\lambda\big)^{k-1}e^{-(t/\lambda)^k}\). Return the log-likelihood (natural log) at a
given point, and the maximum-likelihood estimates with their standard errors from the inverse of the observed
information matrix (the negative Hessian of the log-likelihood in \((k, \lambda)\) at the maximum). There is no closed
form: use Newton's method or Fisher scoring. Return `None` if no unit failed, or if the likelihood has no finite
maximiser, which happens exactly when every failure time equals the largest time in the data.

```
weibull_loglik(times: list, observed: list, shape: float, scale: float) -> float
weibull_censored(times: list, observed: list) -> list         # [shape, scale, se_shape, se_scale]
```

### Example
```
exponential_censored([2, 3, 5], [1, 0, 1])     -> [0.2, 0.1414214]       # 2 failures in 10 units of time
weibull_loglik([1, 2], [1, 0], 1.0, 1.0)       -> -3.0
weibull_censored([1, 2, 3], [1, 1, 1])         -> [2.7385732, 2.2585862, 1.2998876, 0.5017854]
weibull_censored([3, 3, 3], [1, 1, 1])         -> None
```

### Constraints
- 1 to 200 units; times are positive, between \(10^{-6}\) and \(10^{32}\); shapes at the maximum are between 0.3 and 50.
- Some samples are times near \(10^{30}\) clustered within a few percent, where the shape is about 35 and
  \(t^k\) overflows a double; others have scales near \(10^{-4}\) or \(10^{12}\).
- Answers are checked to a relative tolerance of \(10^{-8}\).

### What the interviewer is probing
- Can you write the likelihood of censored data, and say why dropping or ignoring censored units biases the answer?
- Can you reduce a two-parameter maximisation to a monotone one-dimensional equation, and solve it robustly?
- Do you know where standard errors come from (the curvature at the maximum), how to transform them between
  parameterisations, and when the maximum does not exist?
