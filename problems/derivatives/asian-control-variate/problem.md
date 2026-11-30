---
title: Asian Options and a Geometric Control
difficulty: Medium
order: 20
minutes: 30
tags: asian options, control variates, monte carlo
refs: Zhou, ch. 7.3 (Monte Carlo simulation)
---
An Asian call pays \((A - K)^+\) where \(A\) is the **arithmetic** average of the price at fixing dates. A sum of
lognormals has no closed-form distribution, so the price needs Monte Carlo. But the **geometric** average of
lognormals is lognormal, so the geometric Asian has an exact price, and its payoff moves almost in lockstep with
the arithmetic one. Use it as a control variate and the Monte Carlo error collapses.

Black–Scholes dynamics, dividend yield \(q\), continuously compounded rate \(r\). Fixings at \(t_i = iT/n\) for
\(i = 1, \dots, n\) (not at time 0). The call pays at \(T\).

```
geometric_asian_call(S, K, T, r, q, sigma, n) -> float
```
the exact price of \(\big(\prod_{i=1}^n S_{t_i}\big)^{1/n} - K\), floored at zero.

### Parts 2 and 3: Monte Carlo from given normals
`normals` is a list of \(M\) paths, each a list of \(n\) standard normals. Path \(j\) is
\(S_{t_i} = S_{t_{i-1}}\exp\big((r - q - \tfrac12\sigma^2)\Delta t + \sigma\sqrt{\Delta t}\,Z_{j,i}\big)\), \(\Delta t = T/n\), \(S_{t_0} = S\). Let
\(Y_j = e^{-rT}(A_j - K)^+\) and \(G_j = e^{-rT}(\text{geometric}_j - K)^+\).

```
asian_mc(S, K, T, r, q, sigma, normals) -> list    # Part 2: [mean of Y, standard error]
asian_cv(S, K, T, r, q, sigma, normals) -> list    # Part 3: [control-variate estimate, standard error]
```

- Standard error: the sample standard deviation (divisor \(M - 1\)) divided by \(\sqrt M\).
- Control variate: \(\beta = \sum(Y_j - \bar Y)(G_j - \bar G)/\sum(G_j - \bar G)^2\) (0 if the denominator is 0), estimate
  \(\bar Y - \beta(\bar G - G^*)\) with \(G^*\) the exact geometric price, and standard error from the residuals
  \(Y_j - \beta G_j\) (ignore the estimation of \(\beta\)).

### Example
```
geometric_asian_call(100, 100, 1, 0.05, 0, 0.2, 1)    -> 10.450583572185565    # one fixing: a vanilla call
geometric_asian_call(100, 100, 1, 0.05, 0, 0.2, 12)   -> 5.9402002...
asian_mc(100, 100, 1, 0.05, 0, 0.2, [[0.5], [-1.0]])  -> [6.6028821..., 6.6028821...]
```

### Constraints
- \(1 \le n \le 365\), \(2 \le M \le 4000\), \(M \cdot n \le 50{,}000\); \(1 \le S, K \le 10^4\), \(0.5 \le K/S \le 2\),
  \(0.01 \le T \le 5\), \(|r|, q \le 0.1\), \(0.05 \le \sigma \le 1\).
- Answers are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-12}\).

### What the interviewer is probing
- Can you derive the mean and variance of the log of a discrete geometric average (\(\sum_{i,j}\min(t_i, t_j)\))?
- Do you know how a control variate works, the optimal \(\beta\), and that the variance falls by the factor \(1 - \rho^2\)?
- Do you know which way the Asian price sits relative to the vanilla and to the geometric Asian, and why?
