---
title: Fama and MacBeth
difficulty: Medium
order: 15
minutes: 25
tags: fama-macbeth, cross-sectional, t-statistic, newey-west
---
Does a stock characteristic (value, momentum, a signal of yours) earn a return premium? The Fama-MacBeth procedure
answers with one regression per period and one t-test at the end.

`returns[t][i]` is stock \(i\)'s return in period \(t\) and `exposures[t][i]` its list of \(K\) characteristics, known
before that return (already aligned for you). Either may be `None` (the stock is missing that period), and the set
of stocks can change from period to period.

1. For each period, take the stocks with a return and all \(K\) characteristics, and regress the returns on
   \((1, x_1, \dots, x_K)\) by OLS: coefficients \(\hat\lambda_t = (\hat a_t, \hat\lambda_{t,1}, \dots, \hat\lambda_{t,K})\).
   Skip the period if it has fewer than \(K + 2\) stocks or its regression is singular.
2. Over the \(T'\) periods kept, report for each coefficient the mean \(\bar\lambda\) and the t-statistic
   \(\bar\lambda / (s_\lambda/\sqrt{T'})\), with \(s_\lambda\) the **sample** standard deviation (divisor \(T' - 1\)) of the
   \(\hat\lambda_t\).

```
fama_macbeth(returns: list, exposures: list) -> list      # [[a_bar, lambda_bar_1, ...], [t_a, t_1, ...]]
```

Return `None` if fewer than 2 periods are kept. A t-statistic is `None` if that coefficient is the same in every
kept period.

### Example
```
X = [[[0], [1], [2]]] * 3
R = [[1, 2, 3], [0, 3, 6], [2, 4, 6]]          # each period an exact line: (a, slope) = (1, 1), (0, 3), (2, 2)
fama_macbeth(R, X)   -> [[1.0, 2.0], [1.7320508075688774, 3.464101615137755]]      # sqrt(3), 2 sqrt(3)
fama_macbeth([[1, 3], [3, 5], [0, 2]], [[[], []]] * 3)   -> [[2.3333333333333335], [2.6457513110645907]]
```

### Follow-up: autocorrelated slopes
If the premia are persistent (or returns overlap), consecutive \(\hat\lambda_t\) are correlated and the plain standard
error is too small. Return the t-statistics with **Newey-West** standard errors: with \(d_t = \hat\lambda_t - \bar\lambda\)
over the kept periods in time order,

$$\hat\gamma_l = \frac{1}{T'}\sum_{t=l}^{T'-1} d_t\,d_{t-l}, \qquad
\widehat{\mathrm{Var}}(\bar\lambda) = \frac{1}{T'}\Big(\hat\gamma_0 + 2\sum_{l=1}^{L}\Big(1 - \frac{l}{L+1}\Big)\hat\gamma_l\Big).$$

(Lags with no pairs, \(l \ge T'\), contribute nothing. Note the divisor \(T'\) in \(\hat\gamma_0\).)

```
fama_macbeth_nw(returns: list, exposures: list, lags: int) -> list      # [t_a, t_1, ...]

fama_macbeth_nw(R, X, 1)   -> [3.0, 6.0]
```

### Constraints
- \(T \le 120\) periods, \(N \le 150\) stocks, \(0 \le K \le 3\), \(0 \le L \le 12\); values with at most 5 decimals.
- Singular periods in the tests are exactly singular (all exposures equal). Checked to a relative tolerance of
  \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you run the two passes cleanly, with missing data and a changing universe?
- Do you know why Fama-MacBeth standard errors come from the time series of slopes (they absorb cross-sectional
  correlation that pooled OLS standard errors ignore), and what they still miss (autocorrelation, estimated
  regressors)?
- Can you apply the Newey-West correction and say how it changes the answer when premia are persistent?
