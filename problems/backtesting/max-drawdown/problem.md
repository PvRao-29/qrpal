---
title: Maximum Drawdown and Time Under Water
difficulty: Medium
order: 5
minutes: 20
tags: drawdown, equity curve, running maximum
refs: Palomar, Backtesting Portfolios (Backtesting Statistics: drawdown and time under water); Max Dama on Automated Trading, §4.10 (Checklist)
---
You are given a strategy's simple return for each period. Compound them into an equity curve that starts at 1:

$$E_0 = 1, \qquad E_t = E_{t-1}\,(1 + r_t).$$

The **high-water mark** at time \(t\) is the highest equity seen so far, \(H_t = \max_{0 \le s \le t} E_s\) (the
starting value \(E_0 = 1\) counts). The **drawdown** at the end of period \(t\) is the fraction lost since that
peak:

$$D_t = 1 - \frac{E_t}{H_t}.$$

Return the maximum drawdown, \(\max_t D_t\), as a positive fraction (0.25 means the curve fell 25% from a peak).
Return 0.0 if the list is empty or the curve never drops below its high-water mark.

```
max_drawdown(returns: list) -> float
```

### Example
```
max_drawdown([0.10, -0.20, 0.05, -0.10, 0.30]) -> 0.244
```
The equity curve is 1.1, 0.88, 0.924, 0.8316, 1.08108. The peak is 1.1 and the lowest point after it is 0.8316,
so the answer is \(1 - 0.8316 / 1.1 = 0.244\). The last period does not get back to 1.1.

```
max_drawdown([-0.1, -0.1])        -> 0.19    # the starting 1.0 is a peak
max_drawdown([0.01, 0.02, 0.03])  -> 0.0
```

### Follow-up: time under water, and drawdown in dollars
**Longest time under water.** A period is *under water* if the equity at its end is strictly below the high-water
mark (\(D_t > 0\)). Getting back to exactly the old peak ends the spell. Return the length of the longest run of
consecutive under-water periods (0 if there is none).

```
longest_underwater(returns: list) -> int
```

**Drawdown in PnL space.** Some desks quote drawdown in dollars, not percent. Given the additive PnL of each
period, the cumulative PnL is \(C_0 = 0\), \(C_t = C_{t-1} + \text{pnl}_t\), its high-water mark is
\(\max_{0 \le s \le t} C_s\) (the starting 0 counts), and the drawdown is the high-water mark minus \(C_t\). Return
the largest drawdown in PnL units (0.0 if empty or never under water).

```
drawdown_pnl(pnl: list) -> float
```

```
longest_underwater([0.10, -0.20, 0.05, -0.10, 0.30]) -> 4     # periods 2 to 5 all end below 1.1
longest_underwater([-0.5, 1.0])                      -> 1     # 1 -> 0.5 -> 1.0: back at the peak
drawdown_pnl([5, -3, -4, 6, 2, -1])                  -> 7     # cumulative 5, 2, -2, 4, 6, 5
```

### Constraints
- \(0 \le n \le 2 \times 10^5\) periods, every return \(r_t > -1\).
- Float answers are checked to a relative tolerance of \(10^{-9}\); `longest_underwater` must match exactly. The
  tests contain no near-ties between the equity and its high-water mark, only exact ones (a zero return at a
  peak, or a recovery like the one above).
- The largest hidden tests need a single pass: checking every (peak, trough) pair is too slow.

### What the interviewer is probing
- Do you carry a running peak through one pass instead of comparing all pairs or using the global max and min?
- Do you ask which drawdown is meant: percent of the peak on a compounded curve, or dollars on cumulative PnL?
- Can you say why the answer depends on the order of the returns while the total return does not?
