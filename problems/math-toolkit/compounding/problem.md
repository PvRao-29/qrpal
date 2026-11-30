---
title: Compounding and Log Returns
difficulty: Easy
order: 3
minutes: 10
tags: compounding, log returns, exponentials
refs: Max Dama on Automated Trading, §3.1 (the "up x% then down x%" question) and §3.4 (Mental Math)
---
Returns compound: they multiply, they do not add. These six one-liners are the whole vocabulary. Rates and
returns are fractions throughout (0.05 means 5%).

**Effective annual rate.** A bank quotes an annual rate `apr` but credits interest \(m\) times a year, each time
adding `apr / m` of the current balance. Return the fraction by which a deposit actually grows over one year.

```
effective_rate(apr: float, m: int) -> float
```

**Continuous compounding.** Return the limit of `effective_rate(apr, m)` as \(m \to \infty\).

```
continuous_rate(apr: float) -> float
```

**Doubling time.** Money grows continuously at `rate` per year, so it is multiplied by \(e^{\text{rate}\cdot t}\)
after \(t\) years. Return the number of years it takes to double, or `None` if `rate` \(\le 0\) (it never does).

```
doubling_time(rate: float) -> float
```

### Example
```
effective_rate(0.12, 1)   -> 0.12
effective_rate(0.12, 12)  -> 0.126825030131969...   # 1% a month
continuous_rate(0.12)     -> 0.127496851579375...
doubling_time(0.07)       -> 9.902102579427789
```

### Follow-up: simple and log returns
A **simple return** \(R\) takes a price from \(P\) to \(P(1+R)\). The matching **log return** is the logarithm of
the growth factor \(1 + R\).

```
log_return(simple: float) -> float               # the log return equivalent to one simple return
total_simple_return(returns: list) -> float      # one simple return equal to earning each of these in turn
up_then_down(x: float) -> float                  # net simple return after gaining x, then losing x
```

`total_simple_return([])` is 0.0. In `up_then_down`, "losing \(x\)" means a simple return of \(-x\) on the price
reached after the gain.

```
log_return(0.1)                     -> 0.0953101798043...
total_simple_return([0.1, 0.1])     -> 0.21
total_simple_return([0.5, -0.5])    -> -0.25
up_then_down(0.1)                   -> -0.01
```

### Constraints
- \(0.01 \le |\text{apr}| \le 1\), \(1 \le m \le 8760\); `simple` \(> -1\) and every element of `returns` is
  \(> -1\); \(0 \le x \le 1\); up to 1000 returns.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you get from "interest on interest" to \(e\) without looking it up?
- Do you know which kind of return adds across time (log) and which adds across assets (simple)?
- Do you see at once that up 10% then down 10% is a loss, and how big?
