---
title: Quoting with Inventory
difficulty: Hard
order: 14
minutes: 40
tags: market making, inventory, optimisation
refs: Avellaneda & Stoikov (2008), High-frequency trading in a limit order book, Quantitative Finance 8; Max Dama on Automated Trading, §7.2 (Slicing Up Orders: the market maker as a warehouse, and why spreads widen with volatility); MIT Quant Bible, §6.2 (Theory: current position)
---
A market maker who is long does not value the next unit the way the market does: buying it adds to a risk
they already carry, and selling one removes some. The Avellaneda-Stoikov model makes that precise and turns it
into quotes.

**The setting.** The market mid is `mid` and moves like a driftless random walk with volatility `sigma` per
unit of time, in price units (so its variance over the remaining time is \(\sigma^2 \times\) `time_left`). The
maker holds `q` units (negative when short), has risk aversion `gamma`, and has `time_left` until the book is
closed and marked at the mid. A quote posted a distance \(\delta\) from the mid is filled at rate
\(A\,e^{-k\delta}\): the further away, the rarer the fill, and \(k\) says how quickly fills dry up.

**The result** (the model's standard approximation):

- the maker centres the quotes on a **reservation price**

  $$r = \text{mid} - q\,\gamma\,\sigma^2\,(\text{time left}),$$

- with a total **spread** (ask minus bid) of

  $$\gamma\,\sigma^2\,(\text{time left}) + \frac{2}{\gamma}\,\ln\!\Big(1 + \frac{\gamma}{k}\Big),$$

- so the bid is \(r\) minus half the spread and the ask is \(r\) plus half the spread.

```
reservation_price(mid: float, q: float, gamma: float, sigma: float, time_left: float) -> float
optimal_spread(gamma: float, sigma: float, time_left: float, k: float) -> float
quotes(mid: float, q: float, gamma: float, sigma: float, time_left: float, k: float) -> list     # [bid, ask]
skew_to_flatten(q: float, gamma: float, sigma: float, time_left: float) -> float
```

`skew_to_flatten` is the signed shift of the maker's quotes relative to the market: the midpoint of the two
quotes minus `mid`. It is negative when the maker is long.

**A risk-neutral maker has `gamma = 0`.** The spread formula has no value there, only a limit. Return that
limit when `gamma` is 0, and make sure the function is also accurate for a tiny positive `gamma` such as
\(10^{-12}\): evaluated carelessly, the second term loses most of its digits.

### Example
```
reservation_price(100, 3, 0.1, 2, 0.5)   -> 99.4            # long 3: valued 0.6 below the mid
optimal_spread(0.1, 2, 0.5, 1.5)         -> 1.4907704...    # 0.2 + 20 ln(16/15)
quotes(100, 3, 0.1, 2, 0.5, 1.5)         -> [98.6546147..., 100.1453852...]
skew_to_flatten(3, 0.1, 2, 0.5)          -> -0.6
```

### Follow-up: where does the second term come from?
Strip the model down. A **risk-neutral** maker with no inventory worries posts a quote a distance
\(\delta \ge 0\) from fair value. Each fill earns \(\delta\), and fills arrive at rate \(A\,e^{-k\delta}\), so
profit accrues at the rate

$$\delta \cdot A\,e^{-k\delta}.$$

Quote too close and you trade constantly for nothing; too far and you never trade.

```
best_distance_exponential(k: float) -> float
best_distance_power(delta0: float, beta: float) -> float
```

- `best_distance_exponential`: the \(\delta\) that maximises the profit rate above.
- `best_distance_power`: the same question when fills thin out more slowly, as a power law: the fill rate is
  \(A\,(1 + \delta/\delta_0)^{-\beta}\) with \(\beta > 1\), and the profit rate is \(\delta\) times that.

Neither answer depends on \(A\).

```
best_distance_exponential(0.8)   -> 1.25
best_distance_power(1.0, 2.0)    -> 1.0
best_distance_power(0.5, 3.0)    -> 0.25
```

### Constraints
- `mid` \(> 0\); `q` is any real number; `gamma`, `sigma`, `time_left` \(\ge 0\); \(k > 0\), \(\delta_0 > 0\),
  \(\beta > 1\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero), including for
  very small `gamma`.

### What the interviewer is probing
- Do you read the formulas? Inventory moves **both** quotes the same way and leaves the spread alone;
  volatility and time widen the spread, risk aversion pulls on it both ways, and \(A\) appears nowhere.
- Can you set up and solve "margin per fill times fill rate", for more than one fill-rate curve, and connect
  your answer to the limit you needed in `optimal_spread`?
- Do you notice the numerical trap in a formula of the form \(\ln(1 + x)/x\) for small \(x\)?
- Can you say what the model leaves out?
