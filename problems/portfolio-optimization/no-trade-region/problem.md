---
title: The No-Trade Band
difficulty: Medium
order: 8
minutes: 20
tags: no-trade region, transaction costs, mean-variance
---
You hold a position \(x\) in one risky asset (as a fraction of capital) and may trade to a new position \(y\)
before the next period. The asset's expected excess return is \(\mu\) and its volatility \(\sigma > 0\) (per
period), your risk aversion is \(\gamma > 0\), and trading costs \(c_b\) per unit bought, \(c_s\) per unit sold,
plus a quadratic impact cost \(\tfrac{k}{2}(y - x)^2\) with \(k \ge 0\). You choose \(y\) to maximise

$$U(y) = \mu y - \frac{\gamma}{2}\sigma^2 y^2 - c_b\,(y - x)^+ - c_s\,(x - y)^+ - \frac{k}{2}(y - x)^2 .$$

Without costs you would always move to the target \(\mu/(\gamma\sigma^2)\). With proportional costs there is a
whole interval of starting positions from which the best trade is no trade at all. Find it, and the optimal
trade from anywhere.

```
no_trade_band(mu: float, sigma: float, gamma: float, cost_buy: float, cost_sell: float) -> list   # [lo, hi]
rebalance(x: float, mu: float, sigma: float, gamma: float, cost_buy: float, cost_sell: float, impact: float) -> float
```

- `no_trade_band` returns the closed interval of \(x\) from which \(y = x\) is optimal (for any \(k \ge 0\)).
- `rebalance` returns the optimal \(y\). Shorting and leverage are allowed; \(\mu\) may be negative.
- Costs are non-negative; with zero costs the band is a single point.

### Example
```
no_trade_band(0.05, 0.2, 2.5, 0.002, 0.002)                 -> [0.48, 0.52]     # target 0.5
rebalance(0.0, 0.05, 0.2, 2.5, 0.002, 0.002, 0.0)           -> 0.48             # buy to the edge, not to the target
rebalance(0.0, 0.05, 0.2, 2.5, 0.002, 0.002, 0.1)           -> 0.24             # impact: only part of the way
rebalance(0.5, 0.05, 0.2, 2.5, 0.002, 0.002, 0.0)           -> 0.5              # inside the band: stay
```

### Follow-up: a sequence of forecasts
The forecast changes every period. Starting from \(x_0\), apply the one-period rule each period with that
period's \(\mu_t\) (a list `mus`), and return the positions after each trade, the total turnover
\(\sum_t |y_t - y_{t-1}|\) (with \(y_0 = x_0\)) and the total cost paid (proportional plus quadratic).

```
rebalance_path(x0: float, mus: list, sigma: float, gamma: float, cost_buy: float, cost_sell: float, impact: float) -> dict
# {"positions": [...], "turnover": float, "cost": float}
```
```
rebalance_path(0.0, [0.05, 0.06, 0.04, 0.05], 0.2, 2.5, 0.002, 0.002, 0.0)
  -> {"positions": [0.48, 0.58, 0.42, 0.48], "turnover": 0.8, "cost": 0.0016}
```
(This rule is myopic: it ignores that today's trade changes tomorrow's starting point. The truly optimal
multi-period band is narrower or wider depending on how persistent the forecasts are.)

### Constraints
- \(\sigma, \gamma > 0\); \(c_b, c_s, k \ge 0\); up to 5,000 forecasts in a path.
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you optimise a concave function with a kink, using one-sided derivatives (or a subgradient) at \(y = x\)?
- Do you see why proportional costs create a band and quadratic costs create partial adjustment, and what
  happens with both?
- Can you say how the band's width scales with costs, volatility and risk aversion, and why a band beats
  trading to the target every period?
