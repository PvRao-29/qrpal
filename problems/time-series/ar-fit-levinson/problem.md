---
title: Yule-Walker by Levinson-Durbin
difficulty: Hard
order: 13
minutes: 45
tags: ar(p), yule-walker, pacf, autocorrelation
refs: Bester, Interview Primer, appendix C (crib sheet: ARMA(p, q)) and question 18 (AR(1)); Kolter & Do, Linear Algebra Review, §3.7 (The Inverse) and §3.11 (Quadratic Forms and Positive Semidefinite Matrices); Max Dama on Automated Trading, §5.2 (Simulators: lagged correlation)
---
How many lags of a return series (or of a signal) carry information, and how should they be weighted in a
forecast? The classical answer fits an autoregression of order \(p\),

$$x_t - \mu = \phi_1\,(x_{t-1} - \mu) + \dots + \phi_p\,(x_{t-p} - \mu) + \varepsilon_t ,$$

with \(\varepsilon_t\) uncorrelated with the past. Multiply both sides by \(x_{t-i} - \mu\) and take expectations:
for every \(i = 1, \dots, p\),

$$\gamma_i = \sum_{j=1}^{p} \phi_j\,\gamma_{|i-j|} \qquad \text{(the Yule-Walker equations)},$$

where \(\gamma_h\) is the autocovariance at lag \(h\). Replace each \(\gamma_h\) by its sample estimate and solve.

```
autocovariances(xs: list, max_lag: int) -> list    # [g_0, g_1, ..., g_max_lag]
yule_walker(xs: list, p: int) -> list              # [phi_1, ..., phi_p]
```

- `autocovariances`: the standard **biased** estimator, with the overall mean \(\bar x\) of all \(n\) values and
  divisor \(n\) at every lag, for \(h = 0, 1, \dots\) up to `max_lag`:
  $$g_h = \frac{1}{n}\sum_{t=h}^{n-1}(x_t - \bar x)(x_{t-h} - \bar x).$$
  `None` if `max_lag >= n` (this covers the empty list).
- `yule_walker`: the solution \(\phi_1, \dots, \phi_p\) of \(\sum_{j=1}^{p}\phi_j\,g_{|i-j|} = g_i\) for
  \(i = 1, \dots, p\), with the \(g\)'s above. `None` if \(p \ge n\) or the series is constant.

**Cost.** Computing the \(g\)'s is \(O(n\,p)\). A general linear solver then costs \(O(p^3)\), which the Complexity
button (it grows \(p\), with \(n = 2p\)) shows as cubic. The matrix \(g_{|i-j|}\) is symmetric and constant along
its diagonals; use that to solve the order-\(p\) system in \(O(p^2)\) by building the order-\(k\) solution from the
order-\(k-1\) one. The last hidden test has \(p = 1500\).

### Example
```
autocovariances([1, 2, 3, 4, 5], 2)   -> [2.0, 0.8, -0.2]
yule_walker([1, 2, 3, 4, 5], 1)       -> [0.4]                                       # g_1 / g_0
yule_walker([1, 2, 3, 4, 5], 2)       -> [0.5238095238095238, -0.30952380952380953]  # 11/21, -13/42
yule_walker([1, -1, 1, -1], 3)        -> [-0.8333333333333334, 0.0, 0.16666666666666666]  # -5/6, 0, 1/6
```

For order 2 the system is \(2\phi_1 + 0.8\,\phi_2 = 0.8\) and \(0.8\,\phi_1 + 2\phi_2 = -0.2\).

### Follow-up: partial autocorrelations
The **partial autocorrelation** at lag \(k\) is the last coefficient \(\phi_{k,k}\) of the Yule-Walker fit of
order \(k\): how much \(x_{t-k}\) adds to a forecast of \(x_t\) once \(x_{t-1}, \dots, x_{t-k+1}\) are already in it.

```
pacf(xs: list, max_lag: int) -> list    # [phi_11, phi_22, ..., phi_LL] for L = max_lag
```

The list starts at lag 1 (`max_lag = 0` gives `[]`). `None` if `max_lag >= n` or the series is constant. All
\(L\) values together must also cost \(O(n\,L + L^2)\), not one solve per lag.

```
pacf([1, 2, 3, 4, 5], 2)    -> [0.4, -0.30952380952380953]
pacf([1, -1, 1, -1], 3)     -> [-0.75, -0.14285714285714285, 0.16666666666666666]    # -3/4, -1/7, 1/6
```

### Constraints
- \(0 \le n \le 3000\), \(p \ge 1\), `max_lag` \(\ge 0\), \(|x_t| \le 1000\). Constant series in the tests are
  integers, so they are recognisable exactly.
- Checked to a relative tolerance of \(10^{-6}\) (absolute \(10^{-9}\) near zero). Standard library only.

### What the interviewer is probing
- Can you derive the Yule-Walker equations from the model, and see the Toeplitz structure?
- Can you find the order-recursive solution (Levinson-Durbin) yourself, and say why it is \(O(p^2)\)?
- Do you know what the partial autocorrelation measures, how ACF and PACF patterns identify AR and MA models, and
  why Yule-Walker fits are always stationary?
