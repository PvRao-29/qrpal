---
title: Replicating a Payoff with Calls
difficulty: Easy
order: 2
minutes: 12
tags: static replication, arbitrage
refs: Zhou, ch. 6.3 (Option Portfolios: bull spread, straddle)
---
Any payoff that is a piecewise-linear function of the terminal price \(S_T\) can be built, exactly and with no
model, from a bond, the stock and calls struck at its kinks. Once you see that, pricing it only needs the prices of
those calls.

The payoff \(f(S_T)\) for \(S_T \ge 0\) is given by points `xs`, `ys` with `xs[0] = 0 < xs[1] < ... < xs[m]`:
\(f\) is linear between consecutive points, and beyond `xs[m]` it continues as a straight line with slope
`final_slope`. The building blocks, all expiring at \(T\):

- a **bond** paying 1 at \(T\);
- a **share** of the stock (worth \(S_T\) at \(T\));
- a **call** struck at each kink `xs[1..m]`, paying \(\max(S_T - K, 0)\).

```
replicate(xs: list, ys: list, final_slope: float) -> list   # [bonds, shares, [calls at xs[1], ..., calls at xs[m]]]
replication_price(xs, ys, final_slope, S, T, r, q, calls) -> float
```

`replicate` returns the quantities that make the portfolio pay exactly \(f(S_T)\) for every \(S_T \ge 0\); the list
of call quantities has one entry per kink, in order, zeros included (it is empty when `xs = [0]`).
`replication_price` returns today's price of that portfolio, where `calls[i]` is today's price of the call struck at
`xs[i + 1]`, the stock trades at \(S\) with continuous dividend yield \(q\) (so a share delivered at \(T\) costs
\(S e^{-qT}\) today), and a bond costs \(e^{-rT}\) (continuous compounding).

### Example
```
replicate([0, 90, 110], [0, 0, 20], 0)       -> [0.0, 0.0, [1.0, -1.0]]          # a bull call spread
replicate([0, 100], [100, 0], 1)             -> [100.0, -1.0, [2.0]]             # a straddle
replicate([0, 95, 100, 105], [0, 0, 5, 0], 0) -> [0.0, 0.0, [1.0, -2.0, 1.0]]    # a butterfly
replication_price([0, 100], [100, 0], 1, 100, 1, 0.05, 0, [10.45]) -> 16.0229...
```

### Follow-up: puts instead of calls
Build the same payoff from a bond, the stock and **puts** at the same strikes `xs[1..m]`.

```
replicate_puts(xs: list, ys: list, final_slope: float) -> list   # [bonds, shares, [puts at xs[1], ..., puts at xs[m]]]
```
```
replicate_puts([0, 100], [100, 0], 1)        -> [-100.0, 1.0, [2.0]]
```

### Constraints
- \(1 \le\) `len(xs)` \(\le 40\), strikes up to \(10^4\), payoff values and slopes of any sign with magnitude up to
  \(10^4\). Prices: \(0 < S\), \(0 < T \le 10\), \(|r|, |q| \le 0.2\).
- Answers are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you see that the weight of a call at a kink is the **change in slope** there, and that the bond and the stock
  take care of the value and slope at zero?
- Can you price any piecewise-linear payoff from call prices alone, with no model?
- Do you see why the put version uses the same weights, and what parity does to the bond and stock legs?
