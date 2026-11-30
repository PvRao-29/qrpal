---
title: Divide by What?
difficulty: Easy
order: 3
minutes: 15
tags: bias, mean squared error, bias-variance, variance, estimation
---
Let \(SS = \sum_{i=1}^n (x_i - \bar x)^2\) for \(n\) independent draws from \(N(\mu, \sigma^2)\). Dividing by
\(n - 1\) gives the usual unbiased sample variance, dividing by \(n\) gives the maximum-likelihood estimate, and
other divisors are possible. For the estimator \(SS/d\) (any \(d > 0\)), return its **bias**
\(E[SS/d] - \sigma^2\), its **variance** and its **mean squared error** \(E[(SS/d - \sigma^2)^2]\).

```
divisor_risk(n: int, d: float, sigma2: float) -> list      # [bias, variance, mse]
```

You will need \(\mathrm{Var}(SS)\) for normal data: \(SS/\sigma^2\) has a chi-squared distribution with \(n - 1\)
degrees of freedom, whose variance is \(2(n - 1)\).

### Example
```
divisor_risk(10, 9, 1.0)    -> [0.0, 0.2222222, 0.2222222]
divisor_risk(10, 10, 1.0)   -> [-0.1, 0.18, 0.19]
divisor_risk(10, 11, 1.0)   -> [-0.1818182, 0.1487603, 0.1818182]
```

### Follow-up: when the data are not normal
For any distribution with variance \(\sigma^2\) and **kurtosis** \(\kappa = E[(X - \mu)^4]/\sigma^4\) (3 for a
normal, 1 for a fair \(\pm 1\) coin; this is not the excess kurtosis), the sample variance
\(s^2 = SS/(n-1)\) has variance

$$\mathrm{Var}(s^2) = \frac{\sigma^4}{n}\Big(\kappa - \frac{n-3}{n-1}\Big).$$

**(a)** Return \([\text{bias}, \text{variance}, \text{mse}]\) of \(SS/d\) for such a distribution.

**(b)** Return the divisor \(d > 0\) with the smallest MSE (it need not be an integer). It does not depend on
\(\sigma^2\). Return `None` when \(n = 1\), where every divisor has the same MSE.

```
divisor_risk_general(n: int, d: float, sigma2: float, kurtosis: float) -> list
best_divisor(n: int, kurtosis: float) -> float
```

```
best_divisor(10, 3.0)  -> 11.0
best_divisor(4, 1.0)   -> 3.5
```

### Constraints
- \(1 \le n \le 10^{12}\), \(d > 0\), \(\sigma^2 > 0\), \(1 \le \kappa \le 50\).
- Some tests have \(n\) around \(10^{9}\) to \(10^{12}\) with \(d\) close to \(n\): a bias of \(-\sigma^2/n\) has to
  come out right to the stated tolerance.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-15}\) near zero).

### What the interviewer is probing
- Do you know why \(n - 1\) removes the bias, and that unbiased does not mean smallest error?
- Can you write MSE = bias\(^2\) + variance and minimise it over a one-parameter family?
- Do you know what fat tails do to the precision of a variance estimate, and which divisor that favours?
