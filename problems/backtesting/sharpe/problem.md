---
title: Sharpe Ratio and How Long to Believe It
difficulty: Easy
order: 1
minutes: 15
tags: sharpe ratio, t-statistic, annualisation
refs: Palomar, Backtesting Portfolios (Backtesting Statistics: Sharpe ratio, annualized SR, information ratio); Max Dama on Automated Trading, §4.10 (Checklist)
---
A backtest hands you one **excess** return per period (the strategy's return minus the risk-free rate, already
subtracted for you) and tells you how many periods make a year. Return the annualised Sharpe ratio

$$\text{SR} = \frac{\bar r}{s}\,\sqrt{P}$$

where \(\bar r\) is the arithmetic mean of the returns, \(s\) is their **sample** standard deviation (divide the
sum of squared deviations by \(n - 1\), not \(n\)) and \(P\) is `periods_per_year`.

```
sharpe(returns: list, periods_per_year: float) -> float
```

Return `None` if there are fewer than 2 returns, or if every return is the same number (the standard deviation
is zero). Test for "all equal" on the values themselves: a standard deviation computed in floating point can come
out as a tiny non-zero number.

### Example
```
sharpe([0.02, -0.01, 0.03, 0.0, 0.01], 12) -> 2.19089023...
```
The mean is 0.01. The squared deviations sum to 0.001, so \(s^2 = 0.001 / 4 = 0.00025\) and
\(s \approx 0.01581\). The monthly Sharpe is \(0.01 / 0.01581 \approx 0.632\), and \(0.632 \times \sqrt{12} \approx 2.19\).

```
sharpe([0.01, 0.02, 0.03], 252) -> 31.7490157...    # 2 * sqrt(252)
sharpe([0.01, 0.01, 0.01], 252) -> None             # no variation
sharpe([0.01], 252)             -> None
```

### Follow-up: against a benchmark, and how long until you believe it
**Information ratio.** The same statistic on *active* returns \(a_t = \text{portfolio}_t - \text{benchmark}_t\):
mean active return over its sample standard deviation (the tracking error), times \(\sqrt{P}\). The two lists have
the same length. Return `None` if there are fewer than 2 periods or all the active returns are equal (for example,
the portfolio is the benchmark).

```
information_ratio(portfolio: list, benchmark: list, periods_per_year: float) -> float
```

**Years needed.** The t-statistic for "the mean return is not zero" from \(n\) returns is
\(t = \bar r / (s / \sqrt{n})\). Suppose a strategy keeps realising exactly its true annualised Sharpe ratio
`annual_sharpe`. After how many years of data does its t-statistic reach `t_stat`? Derive the answer (it should
not depend on whether you sample daily or monthly) and return it as a float. Return `None` if
`annual_sharpe <= 0`: such a strategy never gets there.

```
years_needed(annual_sharpe: float, t_stat: float) -> float
```

```
information_ratio([0.05, 0.01, 0.02, -0.03, 0.04], [0.03, 0.02, -0.01, -0.03, 0.03], 4) -> 1.26491106...
years_needed(1.0, 2.0) -> 4.0
```
The active returns in the first line are 0.02, -0.01, 0.03, 0.0, 0.01: the series from the first example, now
treated as quarterly.

### Constraints
- \(0 \le n \le 10^4\) returns, `periods_per_year` \(> 0\), `t_stat` \(\ge 0\).
- No compounding anywhere: arithmetic mean, sample standard deviation, multiply by \(\sqrt{P}\).
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you know the conventions cold (excess returns, \(n - 1\), \(\sqrt{P}\) and not \(P\)) and ask about them?
- Can you connect the Sharpe ratio to a t-statistic and say how many years a Sharpe of 1 needs to be significant?
- Do you know what the square-root-of-time rule assumes, and what a Sharpe ratio does not tell you?
