---
title: Bits in a Correlated Signal
difficulty: Easy
order: 3
minutes: 15
tags: mutual information, bivariate normal, signal-to-noise
---
The **mutual information** between two random variables is the expected log ratio of their joint density to the
product of the marginals,

$$I(X;Y) = E\left[\log_2 \frac{p(X, Y)}{p(X)\,p(Y)}\right] = h(Y) - h(Y \mid X),$$

measured here in **bits**. It is the average reduction in uncertainty about \(Y\) from seeing \(X\), and it is
zero exactly when the two are independent. For jointly normal variables it has a closed form. Derive it.

- `mi_bits(rho)`: \((X, Y)\) bivariate normal with correlation \(\rho\) (the means and variances do not matter;
  part of the exercise is to see why).
- `noisy_signal_mi_bits(signal_var, noise_var)`: a signal \(X \sim N(0, \text{signal\_var})\) observed through
  independent noise, \(Y = X + N\) with \(N \sim N(0, \text{noise\_var})\). Return \(I(X;Y)\).

Return `None` when the information is infinite (\(|\rho| = 1\), or a nonzero signal seen without noise).

```
mi_bits(rho: float) -> float
noisy_signal_mi_bits(signal_var: float, noise_var: float) -> float
```

### Example
```
mi_bits(0.0)                    -> 0.0
mi_bits(0.6)                    -> 0.3219281
mi_bits(0.05)                   -> 0.0018056     # a forecast with an information coefficient of 0.05
noisy_signal_mi_bits(3.0, 1.0)  -> 1.0
mi_bits(1.0)                    -> None
```
A forecast whose correlation with next period's return is 0.05 is considered good. How many bits per prediction
is that, and what does the answer suggest about how much data you need to confirm it?

### Follow-up: vectors
Let \((X, Y)\) be a normal vector with covariance matrix `cov` (symmetric positive definite, a list of rows), where
\(X\) is the first `k` coordinates and \(Y\) the remaining ones. Return \(I(X;Y)\) in bits.

```
gaussian_mi_bits(cov: list, k: int) -> float
```
```
gaussian_mi_bits([[1, 0.6], [0.6, 1]], 1)                    -> 0.3219281
gaussian_mi_bits([[1, 1, 1], [1, 2, 1], [1, 1, 2]], 1)      -> 0.7924813   # one signal, two noisy looks
```

### Constraints
- \(-1 \le \rho \le 1\); `signal_var` and `noise_var` are \(\ge 0\) and not both 0, at most \(10^6\).
- Follow-up: dimension at most 4, \(1 \le k < d\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)). Two tests, \(\rho = 10^{-8}\) and a
  signal-to-noise ratio of \(10^{-12}\), are checked with the relative tolerance alone: there \(1 - \rho^2\) and
  \(1 + s/n\) round to 1 in floating point, so use `log1p`.

### What the interviewer is probing
- Can you get the answer from differential entropies, \(h = \tfrac12 \log_2(2\pi e\,\sigma^2)\), and the conditional
  variance of a normal?
- Do you see that the three formulas are one: correlation, signal-to-noise ratio and \(R^2\) are linked, and
  information grows only logarithmically in the signal-to-noise ratio?
- Do you know what mutual information captures that correlation does not, and why it is invariant to monotone
  transformations of each variable?
