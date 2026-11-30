---
title: Value at Risk and Expected Shortfall
difficulty: Medium
order: 10
minutes: 25
tags: value at risk, expected shortfall, tail risk, quantiles
refs: Zhou, ch. 6.4 (Other Finance Questions: Value at risk); Palomar, Backtesting Portfolios (the seven sins: outliers; Backtesting with Synthetic Data: stress testing)
---
**Value at risk** at confidence level \(\alpha\) (say 0.95) is a loss threshold: on a fraction \(\alpha\) of
periods you lose no more than this, and you lose more on at most a fraction \(1 - \alpha\). **Conditional value at
risk** (CVaR, also called expected shortfall) is the average loss on the bad periods at or beyond that threshold.
Both are quoted as positive numbers for a loss.

Estimate both from a list of historical returns with this exact rule:

1. Turn each return into a loss \(\ell_i = -r_i\) and sort the losses in ascending order,
   \(\ell_{(1)} \le \ell_{(2)} \le \dots \le \ell_{(n)}\).
2. Let \(k = \lceil \alpha n \rceil\).
3. \(\text{VaR} = \ell_{(k)}\), the \(k\)-th smallest loss. No interpolation.
4. \(\text{CVaR}\) is the mean of \(\ell_{(k)}, \ell_{(k+1)}, \dots, \ell_{(n)}\): the VaR observation itself and the
   \(n - k\) observations after it in sorted order, \(n - k + 1\) numbers in all. Take them by **position**, so a
   tie with \(\ell_{(k)}\) further down the list is not included.

Return `None` from both functions if the list is empty. A negative answer is possible: it means that even the
threshold outcome is a gain.

```
historical_var(returns: list, level: float) -> float
historical_cvar(returns: list, level: float) -> float
```

Floating point: \(\alpha n\) can come out a hair above a whole number (`0.07 * 100` is `7.000000000000001`),
which would push \(k\) up by one. The tests only use pairs for which `math.ceil(level * n)` gives the intended
\(k\), so you do not need to guard against it here, but you would in production.

### Example
```
returns = [0.02, -0.05, 0.01, -0.01, 0.03, -0.08, 0.0, 0.01, -0.02, 0.04]

historical_var(returns, 0.8)   -> 0.02
historical_cvar(returns, 0.8)  -> 0.05
historical_var(returns, 0.9)   -> 0.05
historical_cvar(returns, 0.9)  -> 0.065
historical_var(returns, 0.95)  -> 0.08     # k = ceil(9.5) = 10: the worst loss
```
The sorted losses are -0.04, -0.03, -0.02, -0.01, -0.01, 0.0, 0.01, 0.02, 0.05, 0.08. At 0.8, \(k = 8\): the
8th is 0.02, and the mean of 0.02, 0.05, 0.08 is 0.05. At 0.9, \(k = 9\): the 9th is 0.05, and the mean of 0.05
and 0.08 is 0.065.

### Follow-up: the normal model
Now assume returns are normal with the given per-period `mean` and standard deviation `sd`, and derive the same
two numbers in closed form.

**Normal VaR.** `z` is the standard normal quantile of the confidence level, \(z = \Phi^{-1}(\alpha)\), handed to
you (1.645 for 95%, 2.326 for 99%). Return the loss that is exceeded with probability \(1 - \alpha\).

```
normal_var(mean: float, sd: float, z: float) -> float
```

**Normal CVaR.** The expected loss given that the loss is at least the normal VaR at confidence `level`. Here
you get the level, not the quantile: find \(z\) yourself (`statistics.NormalDist().inv_cdf` is allowed, or bisect
on `math.erf`), then derive the conditional mean of a normal tail. The answer involves the normal density.

```
normal_cvar(mean: float, sd: float, level: float) -> float
```

```
normal_var(0.001, 0.02, 1.645) -> 0.0319
normal_cvar(0.0, 1.0, 0.5)     -> 0.79788456...     # the average of the upper half of a standard normal
normal_cvar(0.0, 1.0, 0.95)    -> 2.06271280...
```

### Constraints
- \(0 \le n \le 10^4\) returns, \(0 < \text{level} < 1\); `sd` \(> 0\); in `normal_cvar`, \(0.5 \le \text{level} \le 0.999\).
- `historical_var`, `historical_cvar` and `normal_var` are checked to a relative tolerance of \(10^{-9}\),
  `normal_cvar` to \(10^{-6}\) (so a quantile typed in to three decimals is not accurate enough).

### What the interviewer is probing
- Can you turn "the loss exceeded 5% of the time" into an exact order statistic, with the sign and the
  off-by-one right?
- Do you know what VaR leaves out, and why expected shortfall is the better-behaved risk measure?
- Can you integrate a normal tail, and say what happens to a normal VaR when the data have fat tails?
