---
title: Look-Ahead Bias and the One-Bar Lag
difficulty: Medium
order: 4
minutes: 20
tags: look-ahead bias, transaction costs, turnover
refs: Palomar, Backtesting Portfolios (the seven sins: look-ahead bias, transaction costs); Max Dama on Automated Trading, §5.3 (Pitfalls)
---
A backtest has two aligned lists of length \(n\). `returns[t]` is the asset's return over period \(t\) (from the
close of \(t-1\) to the close of \(t\)). `signal[t]` is a number computed from data up to and including the close of
period \(t\): positive means "be long", negative means "be short".

The strategy holds, **during** period \(t\),

$$\text{position}_t = \operatorname{sign}\big(\text{signal}[t - \text{lag}]\big) \quad (t \ge \text{lag}), \qquad \text{position}_t = 0 \quad (t < \text{lag}),$$

where sign is \(+1\), \(0\) or \(-1\) and \(\operatorname{sign}(0) = 0\). For each period:

- gross PnL \(= \text{position}_t \times \text{returns}[t]\)
- trading cost \(= \text{cost} \times |\text{position}_t - \text{position}_{t-1}|\), with \(\text{position}_{-1} = 0\).
  Flipping from long to short trades 2 units. The final position is never closed, so there is no exit cost.
- net PnL = gross PnL - trading cost

Return the list of net PnL, one number per period.

```
strategy_returns(signal: list, returns: list, lag: int, cost: float) -> list
```

With `lag = 0` the position that earns period \(t\)'s return uses a signal that only exists at the end of period
\(t\). That is look-ahead bias. `lag = 1` is the earliest version you could have traded.

### Example
```
signal  = [0.5, -1.0, 0.0, 2.0]
returns = [0.01, 0.02, -0.03, 0.04]

strategy_returns(signal, returns, 1, 0.001) -> [0.0, 0.019, 0.028, -0.001]
strategy_returns(signal, returns, 0, 0.001) -> [0.009, -0.022, -0.001, 0.039]
```
With lag 1 the positions are 0, +1, -1, 0. Gross PnL is 0, 0.02, 0.03, 0. The trades are 0, 1, 2, 1 units, so
the costs are 0, 0.001, 0.002, 0.001.

### Follow-up: turnover and the break-even cost
**Turnover.** The average number of units traded per period, using the same positions and the same
\(\text{position}_{-1} = 0\):

$$\frac{1}{n}\sum_{t=0}^{n-1} |\text{position}_t - \text{position}_{t-1}|.$$

```
turnover(signal: list, lag: int) -> float
```

**Break-even cost.** The cost per unit traded at which the total net PnL (the sum of the list from the first
part) is exactly zero. Return `None` if the strategy never trades. If the strategy loses money before costs the
answer is negative.

```
breakeven_cost(signal: list, returns: list, lag: int) -> float
```

```
turnover(signal, 1)                -> 1.0       # (0 + 1 + 2 + 1) / 4
breakeven_cost(signal, returns, 1) -> 0.0125    # gross 0.05 over 4 units traded
```

### Constraints
- `signal` and `returns` have the same length \(n\), \(0 \le n \le 10^4\). `lag` \(\ge 0\) and `cost` \(\ge 0\). If
  `lag` \(\ge n\) every position is 0.
- `strategy_returns` of empty lists is `[]`. The follow-up functions are only called with \(n \ge 1\).
- PnL is additive (no compounding). Numbers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Are you exact about timestamps: which close a signal is known at, and which return a position earns?
- Do you charge costs on the change in position, including the first entry and the double-sized flip?
- When a first backtest looks spectacular, is your first move to lag the signal and see what survives?
