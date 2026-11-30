---
title: The Option to Exchange (Margrabe)
difficulty: Medium
order: 18
minutes: 20
tags: exchange options, change of numeraire, black-scholes
refs: Zhou, ch. 6.3 (Exchange options)
---
An option to swap one asset for another at \(T\) pays \((S_{1,T} - S_{2,T})^+\). It looks like it needs a model of two
assets and of interest rates. It needs neither interest rates nor anything beyond the vol of the ratio: measure
everything in units of asset 2 and it becomes a plain call with strike 1.

Both assets follow geometric Brownian motions with vols \(\sigma_1, \sigma_2\), correlation \(\rho\) between their
Brownian motions, and continuous dividend yields \(q_1, q_2\). There is a constant interest rate, which you are not
told.

```
exchange_option(S1, S2, T, q1, q2, sigma1, sigma2, rho) -> float
exchange_deltas(S1, S2, T, q1, q2, sigma1, sigma2, rho) -> list     # [dV/dS1, dV/dS2]
```

If \(\sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2 \le 10^{-14}\), treat the ratio's volatility as exactly zero (`exchange_deltas`
is not tested there).

### Example
```
exchange_option(100, 100, 1, 0, 0, 0.2, 0.2, 0.5)      -> 7.96556745...    # ratio vol 20%: the r = 0 ATM call
exchange_option(110, 100, 0.5, 0.02, 0.0, 0.3, 0.25, -0.3) -> 17.967203...
exchange_option(100, 90, 1, 0.0, 0.0, 0.3, 0.3, 1.0)   -> 10.0             # perfectly correlated, same vol
exchange_deltas(100, 100, 1, 0, 0, 0.2, 0.2, 0.5)      -> [0.53982783..., -0.46017216...]
```

### Follow-up: the best of two
```
best_of_two(S1, S2, T, q1, q2, sigma1, sigma2, rho) -> float      # price of max(S1_T, S2_T) paid at T
```

### Constraints
- \(1 \le S_1, S_2 \le 10^4\), \(0.2 \le S_1/S_2 \le 5\), \(0.01 \le T \le 10\), \(0 \le q_1, q_2 \le 0.1\),
  \(0 \le \sigma_1, \sigma_2 \le 1\), \(-1 \le \rho \le 1\).
- Answers are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-12}\) (deltas
  \(10^{-8}\)).

### What the interviewer is probing
- Do you see the change of numeraire, and why the interest rate drops out?
- Do you get the vol of the ratio right, \(\sqrt{\sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2}\), and its edge cases?
- Do you know Euler's theorem for a homogeneous price, \(V = S_1\partial_1V + S_2\partial_2V\)?
