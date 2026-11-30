---
title: KL Divergence Between Gaussians
difficulty: Easy
order: 2
minutes: 15
tags: kl divergence, normal distribution
---
The **relative entropy** (Kullback-Leibler divergence) of a density \(p\) from a density \(q\) is

$$D(p\,\|\,q) = \int p(x) \ln\frac{p(x)}{q(x)}\,dx = E_p\big[\ln p(X) - \ln q(X)\big],$$

in **nats** (natural logarithm). It is the expected log-likelihood ratio per observation in favour of \(p\) when
\(p\) is true: how fast data drawn from \(p\) let you reject \(q\).

Derive it in closed form when \(p = N(\mu_1, \sigma_1^2)\) and \(q = N(\mu_2, \sigma_2^2)\), then for multivariate
normals with independent coordinates, where coordinate \(j\) is \(N(\mu_{1j}, \sigma_{1j}^2)\) under \(p\) and
\(N(\mu_{2j}, \sigma_{2j}^2)\) under \(q\). The arguments are **standard deviations**, not variances.

```
kl_normal(mu1: float, sigma1: float, mu2: float, sigma2: float) -> float      # D(p || q)
kl_diag_normal(mu1: list, sigma1: list, mu2: list, sigma2: list) -> float
```

### Example
```
kl_normal(0, 1, 1, 1)  -> 0.5
kl_normal(0, 1, 0, 2)  -> 0.3181472
kl_normal(0, 2, 0, 1)  -> 0.8068528        # the same two distributions, the other way round
kl_diag_normal([0, 0], [1, 2], [1, 0], [1, 1])  -> 1.3068528
```
Before you code: which of the two directions is larger when \(p\) is narrower than \(q\), and why does the
penalty for a mean shift use \(\sigma_2\) rather than \(\sigma_1\)?

### Follow-up: full covariance
Now \(p = N(\mu_1, \Sigma_1)\) and \(q = N(\mu_2, \Sigma_2)\) in \(d\) dimensions, with symmetric positive definite
covariance matrices given as lists of rows. Return \(D(p\,\|\,q)\) in nats.

```
kl_mvn(mu1: list, cov1: list, mu2: list, cov2: list) -> float
```
```
kl_mvn([0, 0], [[1, 0], [0, 1]], [1, 1], [[2, 1], [1, 2]])  -> 0.5493061
```

### Constraints
- \(\sigma > 0\); means and standard deviations are finite, \(10^{-6} \le \sigma \le 10^{3}\).
- Diagonal case: \(1 \le d \le 50\). Follow-up: \(1 \le d \le 4\), covariance matrices positive definite.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).
- One test has standard deviations that differ by one part in \(10^4\), so \(D\) is about \(10^{-8}\). The variance
  part of your formula is a difference of numbers near 1 there: arrange it so that the small quantity
  \(\sigma_1^2/\sigma_2^2 - 1\) is computed directly and nothing cancels.

### What the interviewer is probing
- Can you get the closed form from \(E_p[\ln p - \ln q]\) using only the first two moments of \(p\)?
- Do you know that \(D \ge 0\) with equality only for equal distributions, that it is not symmetric, and which
  direction punishes a \(q\) that is too narrow?
- Can you connect the mean term to a squared Sharpe-like signal-to-noise ratio, and say how many observations it
  takes to tell \(p\) from \(q\)?
