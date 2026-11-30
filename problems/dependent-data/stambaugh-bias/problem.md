---
title: A Persistent Predictor
difficulty: Hard
order: 8
minutes: 45
tags: stambaugh bias, predictive regression, ar(1), bias, ols
refs: Stambaugh, R. F. (1999), Predictive regressions, Journal of Financial Economics 54(3); Kendall, M. G. (1954), Note on bias in the estimation of autocorrelation, Biometrika 41; Amihud, Y. and Hurvich, C. M. (2004), Predictive regressions: a reduced-bias estimation method, Journal of Financial and Quantitative Analysis 39(4)
---
Does the dividend yield predict stock returns? You regress next period's return on today's yield. The yield is
very persistent, and its shocks are strongly **negatively correlated** with return shocks (when prices jump up,
the yield drops). That combination biases the slope, even though the regressor is "predetermined". Quantify it.

$$r_t = \alpha + \beta\,x_{t-1} + u_t, \qquad x_t = \theta + \rho\,x_{t-1} + v_t, \qquad t = 1, \dots, T,$$

where the pairs \((u_t, v_t)\) are i.i.d. over time with mean 0, \(\mathrm{Var}(v_t) = \sigma_v^2\) and
\(\mathrm{Cov}(u_t, v_t) = \sigma_{uv}\). \(\hat\beta\) is the OLS slope of \(r_t\) on \([1, x_{t-1}]\) and \(\hat\rho\) the OLS
slope of \(x_t\) on \([1, x_{t-1}]\), both over \(t = 1, \dots, T\).

**Part 1: first order.** For an AR(1) estimated with an intercept, Kendall's classic approximation is
\(E[\hat\rho - \rho] \approx -(1 + 3\rho)/T\). Use it (you do not have to derive it) to return the first-order bias
\(E[\hat\beta] - \beta\). Find how the bias of \(\hat\beta\) is tied to the bias of \(\hat\rho\) first: that link is
exact, not an approximation, when \(E[u_t \mid v_1, \dots, v_T]\) is linear in \(v_t\).

```
stambaugh_bias(rho: float, sigma_uv: float, sigma_v: float, T: int) -> float
```

**Part 2: exactly, in a small model.** Take \(x_0 = 0\), \(\theta = 0\), shocks \(v_t = \pm1\) independently with probability
\(\tfrac12\) each, and \(u_t = \gamma v_t + e_t\) where the \(e_t\) are independent of everything else, have mean 0 and
any distribution. Return the **exact** \(E[\hat\beta] - \beta\), the expectation over all randomness. (It depends only on
\(\rho\), \(\gamma\) and \(T\); \(\rho\) may be any real number here, even \(|\rho| \ge 1\).)

```
exact_slope_bias(rho: float, gamma: float, T: int) -> float
```

### Example
```
stambaugh_bias(0.0, -0.5, 1.0, 100)     -> 0.005
stambaugh_bias(0.9, -0.9, 1.0, 60)      -> 0.0555
stambaugh_bias(0.3, 0.02, 0.05, 250)    -> -0.0608
exact_slope_bias(0.5, -0.8, 2)          -> 0.8        # with two periods, E[rhohat - rho] = -1
exact_slope_bias(0.7, 0.0, 10)          -> 0.0
exact_slope_bias(0.9, -0.9, 7)          -> 0.4950564736998889
```

With yearly data (\(T = 60\)), a yield with \(\rho = 0.9\) and \(\gamma = -0.9\), the slope is biased up by 0.056, which
can be the size of the effect you are claiming.

### Follow-up: on data
Given returns \(r_1, \dots, r_T\) (`r`, length \(T\)) and the predictor \(x_0, \dots, x_T\) (`x`, length \(T + 1\)), return
\([\hat\beta, \hat\rho, \hat\gamma, \hat\beta_c]\):

- \(\hat\beta\), \(\hat\rho\): the two OLS slopes above;
- \(\hat\gamma = \sum_t \hat u_t\hat v_t / \sum_t \hat v_t^2\), with \(\hat u_t, \hat v_t\) the residuals of those two regressions;
- \(\hat\beta_c = \hat\beta + \hat\gamma\,(1 + 3\hat\rho)/T\), the first-order bias-corrected slope.

Return `None` if \(T < 3\), if `len(x)` \(\ne T + 1\), if \(x_0, \dots, x_{T-1}\) are all equal, or if every
\(\hat v_t = 0\) (the predictor has no shocks).

```
predictive_regression(r: list, x: list) -> list
```

```
predictive_regression([1, 2, 4], [0, 1, 0, 2])   -> [-0.5, -1.5, 3.0, -4.0]
```

### Constraints
- Part 1: \(-1 < \rho < 1\), \(\sigma_v > 0\), \(T \ge 2\).
- Part 2: \(2 \le T \le 18\), \(|\rho| \le 1.1\), \(|\gamma| \le 2\). Every shock path has a non-constant
  \(x_0, \dots, x_{T-1}\) (because \(x_1 = \pm1 \ne x_0\)), so \(\hat\rho\) is always defined.
- Follow-up: \(T \le 1000\). Degenerate inputs in the tests are integers.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you show \(E[\hat\beta - \beta] = \gamma\,E[\hat\rho - \rho]\) by writing \(u_t = \gamma v_t + e_t\) and substituting
  \(v_t = x_t - \theta - \rho x_{t-1}\)?
- Do you know which way the bias goes for a yield-type predictor (\(\gamma < 0\), \(\hat\rho\) biased down, so \(\hat\beta\)
  biased **up**), and how its size scales with \(\rho\) and \(T\)?
- Can you turn the insight into a correction on data, and say what the correction costs (more variance, and it
  relies on Kendall's approximation)?
