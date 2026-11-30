---
title: The Best of N Backtests
difficulty: Hard
order: 14
minutes: 30
timeout: 30
tags: multiple testing, order statistics, numerical integration
refs: Palomar, Backtesting Portfolios (Backtesting and Its Dangers: backtest overfitting; "Even if your backtest is flawless, it is probably wrong"; deflated Sharpe ratio)
---
You tried \(N\) variations of a strategy and kept the best one. How good should the best look if none of them has
any edge at all?

**Any false positive.** Each of `n_tests` independent tests has a true null hypothesis and is run at significance
level `alpha`, so each one comes out "significant" with probability `alpha`. Return the probability that at least
one does.

```
prob_any_false_positive(n_tests: int, alpha: float) -> float
```

**Expected maximum.** Let \(Z_1, \dots, Z_n\) be independent standard normal variables. Return
\(E[\max(Z_1, \dots, Z_n)]\).

```
expected_max_normal(n: int) -> float
```

There is no closed form for general \(n\). Write the expectation as a one-dimensional integral and evaluate it
numerically. The answer must be right to a relative tolerance of \(10^{-7}\) for every \(n\) up to 10,000, so the
\(\sqrt{2 \ln n}\) rule of thumb and Monte Carlo are not accurate enough. `math.erf`, `math.erfc` and
`statistics.NormalDist` are available.

### Example
```
prob_any_false_positive(20, 0.05) -> 0.64151407...
expected_max_normal(1)            -> 0.0
expected_max_normal(2)            -> 0.56418958...     # 1 / sqrt(pi)
expected_max_normal(3)            -> 0.84628437...     # 3 / (2 sqrt(pi))
```

### Follow-up: how many tries buy a Sharpe ratio?
Suppose a strategy has a true Sharpe ratio of zero. Its annualised Sharpe ratio estimated from `years` years of
data is then approximately normal with mean 0 and standard deviation \(1 / \sqrt{\text{years}}\). Use that
approximation as if it were exact.

**Lucky Sharpe.** You backtest `n_trials` independent zero-edge strategies, each over `years` years, and report
the best. Return the expected annualised Sharpe ratio of the one you report.

```
lucky_sharpe(n_trials: int, years: float) -> float
```

**Trials to fake.** Return the smallest number of independent zero-edge trials for which the expected best
Sharpe ratio is at least `sharpe`. A target of zero or less is reached with 1 trial.

```
trials_to_fake(sharpe: float, years: float) -> int
```

```
lucky_sharpe(2, 4.0)     -> 0.28209479...    # 0.5642 / sqrt(4)
trials_to_fake(0.5, 1.0) -> 2                # one trial expects 0, two expect 0.5642
trials_to_fake(1.0, 1.0) -> 4                # three expect 0.8463, four expect 1.0294
```

### Constraints
- \(1 \le\) `n_tests`, \(0 \le\) `alpha` \(\le 1\) (some tests use a tiny `alpha`, such as \(10^{-10}\): keep its digits); \(1 \le n \le 10^4\); \(1 \le\) `n_trials` \(\le 10^4\); `years` \(> 0\).
- `trials_to_fake`: the answer never exceeds \(10^4\) in the tests, and no test sits within \(10^{-6}\) of a
  boundary between two answers. The expected maximum increases with the number of trials, so you do not have to
  scan every \(N\).
- `prob_any_false_positive` is checked to a relative tolerance of \(10^{-9}\), `expected_max_normal` and
  `lucky_sharpe` to \(10^{-7}\); `trials_to_fake` must match exactly.

### What the interviewer is probing
- Do you know how to get the distribution of a maximum, and can you turn it into an expectation?
- Can you get a trustworthy number out of a numerical integral: where to truncate, how fine a grid, how to check?
- Do you connect the result to research practice: the best of many null backtests looks like skill?
