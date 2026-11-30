---
title: Write the Backtester
difficulty: Hard
order: 13
minutes: 45
tags: backtest loop, transaction costs, look-ahead bias, turnover
refs: Max Dama on Automated Trading, §5.2 (Simulators: backtest), §5.3 (Pitfalls: timetravel, instantaneous communication, transaction costs) and §5.5 (Extra: Michael Dubno, on building a slow backtester that works first); Palomar, Backtesting Portfolios (the seven sins: look-ahead bias, transaction costs; Backtesting Statistics: Implementation shortfall)
---
Every number in this topic comes out of a loop like this one. Write it, for one asset, with every timestamp in
the right place.

**Data.** `prices` holds \(n + 1\) consecutive closing prices. **Period** \(t\), for \(t = 0, \dots, n - 1\), is the
move from `prices[t]` to `prices[t + 1]`. `signal` has one entry per period: `signal[t]` is computed at the
**end** of period \(t\), so it may depend on every price up to and including `prices[t + 1]`.

**Positions.** During period \(t\) the strategy holds

$$\text{position}_t = \operatorname{sign}\big(\text{signal}[t - \text{lag}]\big) \times \text{max\_position} \quad (t \ge \text{lag}), \qquad \text{position}_t = 0 \quad (t < \text{lag})$$

units of the asset, where sign is \(+1\), \(0\) or \(-1\) and \(\operatorname{sign}(0) = 0\). With `lag = 1` the
position for period \(t\) uses a signal that was complete when period \(t\) began: the earliest version anyone
could have traded. With `lag = 0` the position uses information from the end of the period it is already
earning, which is look-ahead. Your function must do what it is told for any `lag`; some tests use 0 so you can
see what it does to the numbers.

**Trades.** The position is changed at the start of the period, at the price `prices[t]`. Going from
\(\text{position}_{t-1}\) to \(\text{position}_t\) (with \(\text{position}_{-1} = 0\)) is **one trade** of
\(|\text{position}_t - \text{position}_{t-1}|\) units. A flip from long to short is one trade of twice
`max_position`. If the position does not change there is no trade. After the last period, whatever is still held
is closed at the final price `prices[n]`: one more trade of \(|\text{position}_{n-1}|\) units, unless the
position is already zero.

**Costs.** Every trade costs

$$\text{units traded} \times \text{price of the trade} \times \frac{\text{cost\_bps}}{10{,}000} \;+\; \text{fixed\_cost}.$$

The product of the first two factors is the trade's **notional**. The cost of the trade at `prices[t]` is charged
to period \(t\). The cost of the final close-out is charged to the last period, \(n - 1\).

**PnL**, in currency, with no compounding:

$$\text{pnl}_t = \text{position}_t \times \big(\text{prices}[t+1] - \text{prices}[t]\big) - \text{costs charged to period } t.$$

```
backtest(prices: list, signal: list, lag: int, max_position: float, cost_bps: float, fixed_cost: float) -> dict
```

Return a dict with exactly these keys:

| key | value |
|---|---|
| `"pnl"` | the list of \(n\) net PnL numbers |
| `"total"` | their sum |
| `"turnover"` | the total notional of all trades, close-out included |
| `"trades"` | the number of trades, close-out included (an int) |
| `"max_drawdown"` | the largest fall of the cumulative net PnL \(C_t = \text{pnl}_0 + \dots + \text{pnl}_t\) from an earlier peak, where \(C = 0\) before the first period counts as a peak; 0.0 if it never falls |
| `"sharpe"` | mean of `pnl` divided by its **sample** standard deviation (\(n - 1\)), not annualised; `None` if \(n < 2\) or every entry of `pnl` is the same number |

### Example
```
prices = [100, 102, 101, 104, 103]          # n = 4 periods
signal = [0.7, 0.2, -1.5, 0.4]

backtest(prices, signal, 1, 10, 10, 1.0) ->
    {"pnl": [0.0, -12.02, 30.0, 4.89], "total": 22.87, "turnover": 4130.0, "trades": 3,
     "max_drawdown": 12.02, "sharpe": 0.32340765...}
```

| period | move | signal used | position | trade at the start | notional | cost | gross PnL | net PnL |
|---|---|---|---|---|---|---|---|---|
| 0 | 100 to 102 | none (\(t < \text{lag}\)) | 0 | none | | | 0 | 0 |
| 1 | 102 to 101 | `signal[0]` = 0.7 | +10 | buy 10 at 102 | 1020 | 1.02 + 1 | -10 | -12.02 |
| 2 | 101 to 104 | `signal[1]` = 0.2 | +10 | none | | | +30 | 30 |
| 3 | 104 to 103 | `signal[2]` = -1.5 | -10 | sell 20 at 104 | 2080 | 2.08 + 1 | +10 | 6.92 |
| close-out | at 103 | | 0 | buy 10 at 103 | 1030 | 1.03 + 1 | | charged to period 3: 6.92 - 2.03 = 4.89 |

Three trades with a total notional of \(1020 + 2080 + 1030 = 4130\). The cumulative PnL is 0, -12.02, 17.98,
22.87, so the worst fall is the 12.02 below the starting zero. `signal[3]` is never used: it only exists once
the last period is over.

The tests tagged **Part 1** have `cost_bps = 0` and `fixed_cost = 0`, so you can get the positions, the trade
count, the turnover and the statistics right first. The **Follow-up** tests switch the costs on.

### Constraints
- \(0 \le n \le 10^5\). `signal` has exactly \(n\) entries. If `prices` has fewer than 2 entries then \(n = 0\):
  return an empty `pnl`, zeros, and `None` for the Sharpe ratio. If `lag` \(\ge n\) every position is 0.
- All prices are positive; `lag` is an integer \(\ge 0\); `max_position` \(> 0\); `cost_bps` \(\ge 0\);
  `fixed_cost` \(\ge 0\).
- Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero); `trades` must be
  exact. In the tests the PnL list is either exactly constant (for example all zeros) or clearly not constant.

### What the interviewer is probing
- Can you state, for every number, when it is known and at which price it trades, and then code exactly that?
- Do you charge costs on the change in position at the trade price, count a flip once, and remember to close?
- Do you test your own loop on a case where the answer is known, such as a signal that peeks?
