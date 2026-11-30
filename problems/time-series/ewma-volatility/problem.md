---
title: EWMA and GARCH Volatility
difficulty: Medium
order: 9
minutes: 25
tags: volatility, exponential weighting, garch, forecasting
refs: Bester, Interview Primer, appendix C (crib sheet: GARCH(p, q)); Max Dama on Automated Trading, §6.2 (Multiple Strategies: "Decompose and Forecasts", variance is predictable with exponentially weighted forecasts) and §4.8 (Toolbox: fast online algorithms)
---
Position sizes, stop levels and risk limits all need tomorrow's volatility, today. The workhorse estimate is an
exponentially weighted average of squared returns (the RiskMetrics recipe), and its mean-reverting cousin is
GARCH(1,1).

Returns \(r_0, r_1, \dots, r_{n-1}\) are given in time order, and their mean is taken to be **zero** (standard at
daily frequency). Write \(\sigma^2_t\) for the forecast of the variance of \(r_t\). It may use \(r_0, \dots, r_{t-1}\)
only: \(r_t\) itself first enters the forecast for \(t + 1\).

$$\sigma^2_0 = \text{init}, \qquad \sigma^2_t = \lambda\,\sigma^2_{t-1} + (1 - \lambda)\,r_{t-1}^2 \quad (t \ge 1).$$

`init` is your variance forecast before any return has been seen.

```
ewma_variance(returns: list, lam: float, init: float) -> list                          # [sigma2_0, ..., sigma2_{n-1}]
ewma_vol_forecast(returns: list, lam: float, init: float, periods_per_year: float) -> float
```

- `ewma_variance` returns a list of the same length as `returns`, aligned so that entry \(t\) is the forecast for
  \(r_t\) (`[]` for no returns).
- `ewma_vol_forecast` is the **annualised volatility forecast for the next, unseen return** \(r_n\):
  \(\sqrt{N\,\sigma^2_n}\) with \(N\) = `periods_per_year`, where \(\sigma^2_n\) is one more step of the
  recursion, the first to use \(r_{n-1}\). With no returns, \(\sigma^2_0 = \text{init}\) is the forecast.

### Example
Returns in percent, so variances are in percent squared:
```
ewma_variance([1, -2, 3], 0.9, 1.0)            -> [1.0, 1.0, 1.3]
ewma_vol_forecast([1, -2, 3], 0.9, 1.0, 252)   -> 22.839439572809138     # sqrt(252 * 2.07), in percent a year
ewma_variance([2.5], 0.94, 1.2)                -> [1.2]                   # r_0 is not known when forecasting r_0
```

### Follow-up: GARCH(1,1)
The EWMA has no anchor: after a calm spell its forecast drifts toward zero and stays wherever the last shocks left
it. GARCH adds a constant that pulls the variance back toward a long-run level. With \(\omega \ge 0\),
\(\alpha \ge 0\), \(\beta \ge 0\) and the same alignment as above:

$$\sigma^2_0 = \text{init}, \qquad \sigma^2_t = \omega + \alpha\,r_{t-1}^2 + \beta\,\sigma^2_{t-1} \quad (t \ge 1).$$

The model behind it: \(r_t = \sigma_t z_t\), with the \(z_t\) independent, mean 0, variance 1, and \(z_t\)
independent of everything before \(t\).

```
garch_variance(returns: list, omega: float, alpha: float, beta: float, init: float) -> list
garch_long_run(omega: float, alpha: float, beta: float) -> float
garch_forecast(omega: float, alpha: float, beta: float, sigma2_next: float, h: int) -> float
```

- `garch_variance`: \([\sigma^2_0, \dots, \sigma^2_{n-1}]\), as for the EWMA.
- `garch_long_run`: the unconditional variance \(E[r_t^2]\) of the stationary process. `None` if
  \(\alpha + \beta \ge 1\) (no stationary variance exists).
- `garch_forecast`: standing at time \(t\), you know the next variance \(\sigma^2_{t+1}\) = `sigma2_next`. Return
  the expected variance \(h\) steps ahead, \(E_t[\sigma^2_{t+h}]\) (which is also \(E_t[r^2_{t+h}]\)), for an integer
  \(h \ge 1\); \(h = 1\) gives `sigma2_next` back. This is defined for **every** \(\alpha + \beta\), including
  \(\alpha + \beta \ge 1\), so it never returns `None`.

```
garch_variance([1, -2, 3], 0.2, 0.1, 0.7, 2.0)   -> [2.0, 1.7, 1.79]
garch_long_run(0.2, 0.1, 0.7)                    -> 1.0
garch_forecast(0.2, 0.1, 0.7, 3.0, 3)            -> 2.28
garch_long_run(0.05, 0.25, 0.75)                 -> None
```

### Constraints
- \(0 \le \lambda \le 1\), `init` \(> 0\), `periods_per_year` \(> 0\), \(0 \le n \le 10^4\), \(|r_t| \le 50\).
- \(0 \le \omega \le 10\), \(0 \le \alpha, \beta \le 1.5\), `sigma2_next` \(> 0\), \(1 \le h \le 500\). When
  \(\alpha + \beta = 1\) in a test, the two are exact binary fractions (such as 0.25 and 0.75), so the sum is exactly 1.
- Checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Is the timing right: does the forecast for \(r_t\) use only returns before \(t\)?
- Can you read the EWMA as a weighted average of past squared returns, and say what \(\lambda = 0.94\) means as a
  half-life?
- Can you derive the long-run variance and the multi-step GARCH forecast by taking expectations of the recursion,
  and explain why the EWMA forecast is flat in the horizon while GARCH reverts?
