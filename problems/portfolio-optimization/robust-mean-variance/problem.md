---
title: Robust Mean–Variance
difficulty: Hard
order: 15
minutes: 45
tags: robust optimisation, mean-variance, root finding
---
You do not trust your estimate \(\hat\mu\) (`mu_hat`) of the expected returns. All you are willing to say is that
the true \(\mu\) lies in the ellipsoid

$$\mathcal U = \{\mu : (\mu - \hat\mu)^\top\Omega^{-1}(\mu - \hat\mu) \le \kappa^2\},$$

where \(\Omega\) (`omega`, positive definite) is the shape of the estimation error (for example \(\Sigma/T\)) and
\(\kappa \ge 0\) (`kappa`) is how many "standard errors" you want to be protected against. A robust investor
maximises the worst case over the ellipsoid:

$$\max_w\; \min_{\mu \in \mathcal U}\; \mu^\top w - \frac{\gamma}{2}\,w^\top\Sigma w \qquad \text{subject to} \qquad \mathbf 1^\top w = 1,$$

with \(\Sigma\) (`cov`) positive definite, \(\gamma > 0\), and shorting allowed.

1. Solve the inner minimisation in closed form: return the worst-case expected return of a given portfolio.
2. Solve the robust problem. It has no closed form for a general \(\Omega\), but for each value of the scalar
   \(s = \sqrt{w^\top\Omega w}\) the optimality conditions are **linear** in \(w\). Find the \(s\) that is consistent
   with its own \(w\) by a one-dimensional root search, and argue that the root exists and is unique.

```
worst_case_mean(weights: list, mu_hat: list, omega: list, kappa: float) -> float
robust_weights(mu_hat: list, cov: list, omega: list, gamma: float, kappa: float) -> list
```

### Example
```
worst_case_mean([0.5, 0.5], [0.08, 0.10], [[0.01, 0], [0, 0.04]], 0.5)            -> 0.034098
robust_weights([0.08, 0.10], [[0.04, 0], [0, 0.09]], [[0.04, 0], [0, 0.09]], 2, 0)  -> [0.615385, 0.384615]
robust_weights([0.08, 0.10], [[0.04, 0], [0, 0.09]], [[0.01, 0], [0, 0.04]], 3, 0.5)
                                                                                  -> [0.706366, 0.293634]
```
The second line is plain mean–variance (\(\kappa = 0\)). In the third, robustness pulls the portfolio towards the
asset whose mean is better known and towards lower risk.

### Follow-up: without the budget
Drop \(\mathbf 1^\top w = 1\) (the rest is in cash). Now \(w = 0\) can be optimal: find exactly when, and return
the robust position otherwise. When \(\Omega = \Sigma\) the answer is a closed form you should recognise.

```
robust_weights_unbudgeted(mu_hat: list, cov: list, omega: list, gamma: float, kappa: float) -> list
```
```
robust_weights_unbudgeted([0.08, 0.10], [[0.04, 0], [0, 0.09]], [[0.04, 0], [0, 0.09]], 2, 0.2)  -> [0.615889, 0.342161]
robust_weights_unbudgeted([0.08, 0.10], [[0.04, 0], [0, 0.09]], [[0.04, 0], [0, 0.09]], 2, 0.6)  -> [0.0, 0.0]
```

### Constraints
- \(1 \le n \le 8\); `cov` and `omega` are exactly symmetric with smallest eigenvalue at least \(10^{-3}\) times their
  largest.
- In the unbudgeted tests, \(\hat\mu^\top\Omega^{-1}\hat\mu\) is never within \(10^{-6}\) (relative) of \(\kappa^2\).
- Weights and values are checked to a relative tolerance of \(10^{-8}\) (absolute \(10^{-11}\)).

### What the interviewer is probing
- Can you solve the inner problem with Cauchy–Schwarz and see that robustness adds a norm penalty
  \(\kappa\sqrt{w^\top\Omega w}\) (a second-order cone term) to the objective?
- Can you reduce a non-quadratic optimisation to a scalar fixed point, bracket it, and justify uniqueness?
- Do you see what robustness does: shrink towards the minimum-risk portfolio, and, without a budget, refuse to
  invest when the estimate is within the error ellipsoid of zero?
