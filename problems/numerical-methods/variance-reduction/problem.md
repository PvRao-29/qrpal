---
title: Antithetic and Control Variates
difficulty: Medium
order: 14
minutes: 25
tags: monte carlo, antithetic variates, control variates
---
A Monte Carlo estimate's error falls like \(1/\sqrt n\): a ten times smaller error costs a hundred times more
paths. Variance reduction changes the constant instead. Two tricks are worth knowing cold, here on the simplest
problem, estimating \(\theta = E\,f(U)\) for \(U \sim \text{Uniform}(0, 1)\).

**Antithetic variates.** Use every uniform twice, as \(u\) and \(1 - u\):
\(\hat\theta_A = \frac1n \sum_i \tfrac12\big(f(u_i) + f(1 - u_i)\big)\).

**Control variate.** \(U\) has known mean \(\tfrac12\). Subtract a multiple of its sampling error:
\(\hat\theta_C = \bar y - \hat\beta\,(\bar u - \tfrac12)\), where \(y_i = f(u_i)\) and \(\hat\beta =
\sum_i (u_i - \bar u)(y_i - \bar y) / \sum_i (u_i - \bar u)^2\) is the sample regression slope of \(y\) on
\(u\).

The integrand is given as `kind` and `param`: `("exp", a)` is \(f(u) = e^{a u}\); `("poly", coeffs)` is the
polynomial with these coefficients, highest degree first.

### Part 1: the estimates
Compute both estimates from the uniforms you are given.

```
antithetic_estimate(kind: str, param, us: list) -> float
control_variate_estimate(kind: str, param, us: list) -> float
```

### Follow-up: how much does each one buy?
Return the exact **variance reduction factor** of each method: the variance of plain Monte Carlo divided by the
variance of the method, **for the same number of evaluations of \(f\)**.

- Antithetic: one pair costs two evaluations, so the factor is
  \(\operatorname{Var} f(U) \big/ \big(2 \operatorname{Var} \tfrac12[f(U) + f(1 - U)]\big)\).
- Control variate: with the best \(\beta\) (known exactly), the factor is
  \(\operatorname{Var} f(U) \big/ \operatorname{Var}\big(f(U) - \beta U\big)\).

Return `None` when a factor is undefined: \(f\) constant (no variance to reduce), or a method that removes all the
variance (an infinite factor).

```
antithetic_vrf(kind: str, param) -> float
control_vrf(kind: str, param) -> float
```

### Example
```
antithetic_estimate("poly", [3.0, 2.0], [0.1, 0.4, 0.7, 0.9])         -> 3.5     # exact for a line
control_variate_estimate("poly", [3.0, 2.0], [0.1, 0.4, 0.7, 0.9])    -> 3.5
antithetic_vrf("poly", [1.0, 0.0, 0.0])      -> 8.0      # f(u) = u^2
control_vrf("poly", [1.0, 0.0, 0.0])         -> 16.0
antithetic_vrf("poly", [1.0, -1.0, 0.25])    -> 0.5      # f(u) = (u - 1/2)^2: antithetics double the variance
antithetic_vrf("poly", [2.0, 1.0])           -> None     # 2u + 1: no variance left
```

### Constraints
- `us`: 2 to 2000 numbers in \((0, 1)\), not all equal. Estimates are checked to a relative \(10^{-10}\).
- `exp`: \(0.5 \le |a| \le 5\). `poly`: degree at most 6, coefficients at most \(10^6\) in absolute value (a
  large constant term is allowed and tested). Factors are checked to a relative \(10^{-8}\).
- `fractions.Fraction` is allowed and recommended for the polynomial moments: \(E f^2 - (E f)^2\) in floating
  point loses about \(2\log_{10}\) of the constant term's size in digits.

### What the interviewer is probing
- Why do antithetics help for monotone \(f\), and when do they hurt?
- Can you derive both factors in terms of a correlation: \(1/(1 + \rho_{f(U), f(1-U)})\) and
  \(1/(1 - \rho_{f(U), U}^2)\)?
- Do you see that the control-variate estimate with an estimated \(\beta\) is a regression, and what that costs?
- Do you compute a variance without cancellation when the mean is large?
