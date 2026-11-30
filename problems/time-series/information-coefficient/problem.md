---
title: Information Coefficient
difficulty: Medium
order: 7
minutes: 25
tags: correlation, rank correlation, signal evaluation
refs: Max Dama on Automated Trading, §4.8 (Toolbox: IC before and after each transformation) and §5.2 (Simulators: correlation and the information horizon); MIT Quant Bible, §5.1 (Pearson vs Spearman rank correlation)
---
Before a signal gets anywhere near a backtest, the first number people ask for is its **information
coefficient**: the correlation between the signal and the return that came **after** it.

You are given two equal-length lists. `signal[i]` is the signal's value at observation \(i\) and
`fwd_returns[i]` is the return realised afterwards, already lined up with it.

```
ic(signal: list, fwd_returns: list) -> float
```

Return the Pearson correlation of the two lists. Return `None` if there are fewer than 2 observations or if either
list is constant (its values are all equal).

### Example
```
ic([1, 2, 3], [1, 2, 4])          -> 0.9819805060619657     # sqrt(27/28)
ic([1, 2, 3, 4], [2, 4, 6, 8])    -> 1.0
ic([1, 2, 3, 4], [1, -1, -1, 1])  -> 0.0
ic([3, 3, 3], [1, 2, 3])          -> None
```

### Follow-up: ranks and decay
```
rank_ic(signal: list, fwd_returns: list) -> float
ic_decay(signal: list, returns: list, max_lag: int) -> list
```

- `rank_ic` is the **Spearman** correlation: replace each list by its ranks (1 for the smallest value) and take the
  Pearson correlation of the ranks. Tied values all receive the **average** of the ranks they span, so `[1, 2, 2, 3]`
  has ranks `[1, 2.5, 2.5, 4]`. `None` in the same cases as `ic`.
- `ic_decay` takes two time series of the same length \(n\): `signal[t]` is known at time \(t\) and `returns[t]` is
  the return of period \(t\). For each lag \(\ell\) from 1 to `max_lag` (in that order) compute the Pearson
  correlation of the pairs \((\text{signal}[t], \text{returns}[t + \ell])\) over every \(t\) for which both exist,
  \(t = 0, \dots, n - 1 - \ell\). An entry is `None` if fewer than 2 pairs exist or either side of them is constant.
  `max_lag = 0` gives `[]`.

```
rank_ic([1, 2, 3, 4, 5], [2, 1, 4, 3, 5])        -> 0.8
rank_ic([1, 2, 3, 4, 1000], [2, 1, 4, 3, 5])     -> 0.8                  # only the order matters
rank_ic([1, 2, 2, 3], [1, 3, 2, 4])              -> 0.9486832980505138   # ranks [1, 2.5, 2.5, 4] vs [1, 3, 2, 4]

ic_decay([1, -1, 2, -2, 3, -3], [0, 0, 1, -1, 2, -2], 3)
    -> [-0.9912407071619304, 1.0, -0.9958705948858224]   # this signal shows up in returns two periods later
ic_decay([1, 2, 3], [1, 3, 2], 3)                -> [-1.0, None, None]
```

### Constraints
- \(0 \le n \le 2000\), `max_lag` between 0 and 50, values within \(\pm 10^4\).
- Checked to a relative tolerance of \(10^{-6}\) (absolute \(10^{-9}\) near zero).
- Constant inputs in the tests are integers, so a zero variance is exactly zero.
- Standard library only; write the correlation and the ranking yourself.

### What the interviewer is probing
- Can you write a correlation from scratch and handle the degenerate cases?
- Do you rank with ties correctly (and know the \(1 - 6\sum d^2 / (n(n^2-1))\) shortcut fails with ties)?
- Is the lag alignment right: signal at \(t\) against returns strictly after \(t\), never the other way round?
- Can you read a decay curve: what it says about holding period, turnover and how fast you need to trade?
