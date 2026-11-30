---
title: Equity Curve and CAGR
difficulty: Easy
order: 1
minutes: 10
tags: equity curve, compounding, annualisation
refs: Palomar, Backtesting Portfolios (Backtesting Statistics: Performance: PnL, annualized return); Max Dama on Automated Trading, §4.10 (Checklist: equity curve)
---
A backtest hands you one **simple return** per period: 0.02 means the account grew by 2% over that period. If
everything is reinvested, the account compounds. Starting from 1,

$$E_0 = 1, \qquad E_t = E_{t-1}\,(1 + r_t).$$

Write the three functions every backtest report starts from.

```
equity_curve(returns: list) -> list                        # [E_1, ..., E_n]
total_return(returns: list) -> float                       # E_n - 1
cagr(returns: list, periods_per_year: float) -> float      # compound annual growth rate
```

- `equity_curve` returns one number per period. The starting value \(E_0 = 1\) is **not** in the list, so an empty
  input gives `[]`.
- `total_return` is the fraction gained or lost over the whole record: 0.0 for an empty list.
- `cagr` is the constant yearly return that would have produced the same final equity over the same span. The
  record covers \(n / P\) years, where \(n\) is the number of returns and \(P\) is `periods_per_year`, so the CAGR
  \(g\) solves \((1 + g)^{n/P} = E_n\). Return `None` if the list is empty, or if any return is \(\le -1\): the
  account was wiped out (the curve touched zero or went below), and a growth rate means nothing after that.

### Example
```
equity_curve([0.10, -0.20, 0.05, -0.10, 0.30]) -> [1.1, 0.88, 0.924, 0.8316, 1.08108]
total_return([0.10, -0.20, 0.05, -0.10, 0.30]) -> 0.08108
cagr([0.10, -0.20, 0.05, -0.10, 0.30], 1)      -> 0.01571429...   # five yearly returns: 1.08108^(1/5) - 1
cagr([0.21], 0.5)                              -> 0.1             # one two-year period: 1.21^(1/2) - 1
cagr([0.5, -1.0, 0.2], 12)                     -> None            # wiped out in the second month
```
The five returns add up to 0.15, but the account only gained 0.08108: returns multiply, they do not add.

### Follow-up: PnL in units
Many desks do not compound at all. They hold a number of **units** (shares, contracts) and count currency.
`positions[t]` is the number of units held over the move from `prices[t]` to `prices[t + 1]` (negative means
short), so `prices` has one more entry than `positions`. Return the PnL of each period:

$$\text{pnl}_t = \text{positions}[t] \times \big(\text{prices}[t+1] - \text{prices}[t]\big).$$

```
pnl_from_positions(positions: list, prices: list) -> list
```

```
pnl_from_positions([10, 10, -5], [100, 102, 101, 99]) -> [20, -10, 10]
```
Ten units gain 2 each, then lose 1 each; five units short gain 2 each when the price falls from 101 to 99. The
total PnL is the plain sum, 20. Nothing is reinvested, so nothing compounds.

### Constraints
- \(0 \le n \le 10^4\) returns; `periods_per_year` \(> 0\) and need not be a whole number.
- `equity_curve` and `total_return` are only called with returns \(\ge -1\) (a return of exactly \(-1\) leaves the
  equity at 0 from then on). `cagr` must handle any returns and apply the `None` rule above.
- `pnl_from_positions`: `len(prices) == len(positions) + 1`; empty positions give `[]`. No costs here.
- Floats are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you know that simple returns compound by multiplication, and that a sum of returns is not a total return?
- Can you annualise a growth rate with the right exponent, for any sampling frequency and record length?
- Do you ask which accounting is meant: reinvested fractions of equity, or a fixed number of units?
