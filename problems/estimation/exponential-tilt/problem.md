---
title: Tilting a Distribution
difficulty: Easy
order: 4
minutes: 15
tags: exponential family, sufficient statistic, maximum likelihood, numerical stability
---
Start from a **base measure**: a finite list of distinct support points `values` with positive `weights`
\(h(x)\) (not necessarily summing to one). For each real \(\eta\), **tilting** gives the distribution

$$p_\eta(x) = h(x)\,e^{\eta x - A(\eta)}, \qquad A(\eta) = \log\sum_{x} h(x)\,e^{\eta x}.$$

Every one-parameter exponential family looks like this: with \(h(k) = 1/k!\) on \(k = 0, 1, 2, \dots\) you get the
Poisson laws, with \(h(k) = \binom nk\) the binomials.

Return \(A(\eta)\) (natural log), the mean and the variance of \(p_\eta\).

```
tilted_family(values: list, weights: list, eta: float) -> list    # [A, mean, variance]
```

### Example
```
tilted_family([0, 1], [1, 1], 0.0)              -> [0.6931472, 0.5, 0.25]
tilted_family([0, 1], [1, 1], 1.0986123)        -> [1.3862944, 0.75, 0.1875]    # eta = log 3
tilted_family([0, 1, 2], [1, 1, 1], 30.0)       -> [60.0, 2.0, 9.358e-14]       # almost a point mass at 2
```

### Follow-up: what the data can tell you about eta
Let `xs` be an iid sample from \(p_\eta\) (every entry is one of the support points).

**(a)** Return the natural log of the likelihood ratio \(P(\text{xs} \mid \eta_1)/P(\text{xs} \mid \eta_0)\)
(0 for an empty sample).

**(b)** Return the maximum-likelihood estimate of \(\eta\), or `None` if the likelihood has no finite maximiser
(this includes a support with a single point, and an empty sample).

```
tilted_log_lr(values: list, weights: list, xs: list, eta1: float, eta0: float) -> float
tilted_mle(values: list, weights: list, xs: list) -> float
```

```
tilted_log_lr([0, 1], [1, 1], [1, 1, 0], 1.0986123, 0.0) -> 0.1177830     # log(9/8)
tilted_mle([0, 1], [1, 1], [1, 1, 0, 1])                  -> 1.0986123     # log 3: p = 3/4
tilted_mle([0, 1], [1, 1], [1, 1, 1])                     -> None
```

### Constraints
- 1 to 61 support points between -10 and 60; weights between \(10^{-300}\) and \(10^{3}\); \(|\eta| \le 800\);
  up to 2000 observations.
- \(e^{\eta x}\) can overflow a double. Some tilts put all but \(10^{-13}\) of the mass on one point, and the
  variance must still come out to the relative tolerance.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) near zero; \(10^{-30}\) for a
  variance that is zero to double precision).

### What the interviewer is probing
- Do you know that \(A'\) and \(A''\) are the mean and variance, and why \(A\) is convex?
- Can you see from the likelihood that \(\sum x_i\) is sufficient, and that the MLE matches the mean?
- Do you recognise when the MLE runs off to infinity, and do you compute a log-sum-exp and a variance stably?
