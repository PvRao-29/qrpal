---
title: Volatility Targeting Without Look-Ahead
difficulty: Medium
order: 8
minutes: 20
tags: volatility, position sizing, look-ahead bias
refs: Palomar, Backtesting Portfolios (the seven sins: look-ahead bias; Backtesting Statistics: General characteristics: leverage); Max Dama on Automated Trading, §5.3 (Pitfalls: timetravel)
---
A strategy's raw returns are calm in some months and wild in others. **Volatility targeting** scales the
exposure each period so that the strategy runs at roughly the same risk all the time: hold more when recent
volatility was low, less when it was high. The scale for period \(t\) has to be chosen **before** period \(t\)
happens.

`returns[t]` is the raw return of period \(t\). For each \(t \ge \text{window}\):

1. Take the `window` returns strictly before \(t\): `returns[t - window]`, ..., `returns[t - 1]`.
2. Their annualised volatility is \(v_t = s_t \sqrt{P}\), with \(s_t\) the **sample** standard deviation of those
   `window` numbers (divide by `window - 1`) and \(P\) = `periods_per_year`.
3. The weight is \(w_t = \min(\text{cap},\ \text{target} / v_t)\).

The weight is `None` for \(t < \text{window}\) (not enough history) and whenever the `window` returns are all
equal (\(v_t = 0\)). Test for "all equal" on the values themselves: a standard deviation computed in floating
point can come out as a tiny non-zero number. Return the list of weights, one per period.

```
vol_target_weights(returns: list, window: int, target: float, periods_per_year: float, cap: float) -> list
```

### Example
```
returns = [0.01, -0.01, 0.03, 0.03, 0.01, 0.012, 0.02]

vol_target_weights(returns, 2, 0.10, 50, 2.0) -> [None, None, 1.0, 0.5, None, 1.0, 2.0]
```
With a window of 2 the sample standard deviation of \(a, b\) is \(|a - b| / \sqrt2\), and \(\sqrt{50}/\sqrt{2} = 5\),
so here \(v_t = 5\,|a - b|\):

| \(t\) | window | \(v_t\) | \(0.10 / v_t\) | weight |
|---|---|---|---|---|
| 2 | 0.01, -0.01 | 0.10 | 1.0 | 1.0 |
| 3 | -0.01, 0.03 | 0.20 | 0.5 | 0.5 |
| 4 | 0.03, 0.03 | 0 | undefined | `None` |
| 5 | 0.03, 0.01 | 0.10 | 1.0 | 1.0 |
| 6 | 0.01, 0.012 | 0.01 | 10 | 2.0 (capped) |

### Follow-up: what did you actually get?
**Scaled returns.** The return of the vol-targeted strategy in period \(t\) is \(w_t \times \text{returns}[t]\),
or `None` where the weight is `None`.

```
scaled_returns(returns: list, window: int, target: float, periods_per_year: float, cap: float) -> list
```

**Realised volatility.** The annualised sample standard deviation of the entries of `scaled` that are not `None`
(the `None` entries are skipped, not counted as zeros). Return `None` if fewer than 2 entries are left.

```
realised_vol(scaled: list, periods_per_year: float) -> float
```

```
scaled_returns(returns, 2, 0.10, 50, 2.0)                    -> [None, None, 0.03, 0.015, None, 0.012, 0.04]
realised_vol([None, None, 0.03, 0.015, None, 0.012, 0.04], 50) -> 0.09280355...
```

**The trap.** It is easy to write the window so that it ends **at** \(t\) (`returns[t - window + 1 .. t]`)
instead of just before it. That version uses the return it is about to scale. The visible test "Two shocks"
has 18 daily returns with two isolated shocks of 5%, a window of 4 and a target of 10%. The last two visible
tests feed `realised_vol` the scaled series from the honest window and from the window ending at \(t\). The
honest series realises 38%. The look-ahead series reports a smooth 9.4%, a result nobody could have traded.

### Constraints
- \(0 \le n \le 5000\) returns, \(2 \le \text{window} \le 252\), `target` \(> 0\), `cap` \(> 0\),
  `periods_per_year` \(> 0\). If \(n \le \text{window}\) every weight is `None`.
- Floats are checked to a relative tolerance of \(10^{-9}\). A plain loop over each window is fast enough.

### What the interviewer is probing
- Are you exact about which returns are known when the weight for period \(t\) is set?
- Do you handle the warm-up, a window with no variation and the leverage cap without being told twice?
- Can you say why the look-ahead version looks smoother, and what a volatility target can and cannot promise?
