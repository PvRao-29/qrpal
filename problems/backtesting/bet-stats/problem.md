---
title: Bets, Holding Periods and Concentration
difficulty: Medium
order: 3
minutes: 20
tags: backtest statistics, bets, hit ratio, concentration
refs: Palomar, Backtesting Portfolios (Backtesting Statistics: ratio of longs, frequency of bets, average holding period, hit ratio, returns concentration)
---
A backtest report describes how a strategy trades, not just how much it makes. You are given the signed position
held during each period: positive is long, negative is short, zero is flat, and the magnitude is the size.

A **bet** is a maximal run of consecutive periods in which the position keeps the same non-zero sign. A bet ends
when the position goes flat or flips to the other side. A flip starts a new bet straight away, with no flat
period in between. Changing the size without changing the sign does **not** start a new bet.

```
count_bets(positions: list) -> int          # number of bets
average_holding(positions: list) -> float   # mean number of periods per bet; None if there are no bets
ratio_of_longs(positions: list) -> float    # fraction of bets that are long; None if there are no bets
```

### Example
```
positions = [0, 1, 1, 2, 0, -1, -1, 1, 0, 0, -3]

count_bets(positions)      -> 4
average_holding(positions) -> 1.75
ratio_of_longs(positions)  -> 0.5
```
The bets are `[1, 1, 2]` (long, 3 periods), `[-1, -1]` (short, 2 periods), `[1]` (long, 1 period) and `[-3]`
(short, 1 period): \((3 + 2 + 1 + 1)/4 = 1.75\).

### Follow-up: which bets paid, and how concentrated are the gains?
**Hit ratio.** `returns[t]` is the asset's return in period \(t\), aligned with `positions`. The PnL of a period is
`positions[t] * returns[t]` and the PnL of a bet is the sum over its periods. Return the fraction of bets whose
PnL is strictly positive (a bet that breaks even is not a hit). Return `None` if there are no bets.

```
hit_ratio(positions: list, returns: list) -> float
```

**Returns concentration.** Take the strictly positive entries of a list of strategy returns,
\(r^+_1, \dots, r^+_T\), and turn them into weights \(w_t = r^+_t / \sum_s r^+_s\). Return the normalised
Herfindahl index

$$h^+ = \frac{\sum_t w_t^2 - 1/T}{1 - 1/T}.$$

It is 0 when every positive return is the same size and approaches 1 when a single period supplies almost all of
the gains. Return `None` if there are fewer than 2 positive returns.

```
returns_concentration(returns: list) -> float
```

```
returns = [0.01, 0.02, -0.01, 0.01, 0.03, 0.01, -0.02, -0.01, 0.02, 0.01, 0.01]
hit_ratio(positions, returns) -> 0.5     # bet PnLs: +0.03, +0.01, -0.01, -0.03

returns_concentration([0.05, -0.01, 0.01, 0.01, -0.02, 0.01]) -> 0.25
```
In the last line the positive returns are 0.05, 0.01, 0.01, 0.01, with weights 0.625, 0.125, 0.125, 0.125. Their
squares sum to 0.4375 and \((0.4375 - 0.25)/(1 - 0.25) = 0.25\).

### Constraints
- \(0 \le n \le 10^4\) periods; `positions` and `returns` have the same length in `hit_ratio`.
- Float answers are checked to a relative tolerance of \(10^{-9}\); `count_bets` must match exactly.
- In the tests no bet has a PnL closer to zero than \(10^{-9}\), except bets that break even exactly.

### What the interviewer is probing
- Do you distinguish bets from trades and from periods, and handle a flip with no flat period in between?
- Do you ask what happens with no bets, a break-even bet, or fewer than two winning periods?
- Can you say what each number warns you about: a directional bias, too few independent bets, gains that come
  from a handful of periods?
