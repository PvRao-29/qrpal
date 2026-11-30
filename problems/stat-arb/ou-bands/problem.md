---
title: How Wide to Set the Bands
difficulty: Medium
order: 9
minutes: 30
tags: ornstein-uhlenbeck, first passage, transaction costs
---
A spread follows the Ornstein-Uhlenbeck process \(dX_t = \kappa(\mu - X_t)\,dt + \sigma\,dW_t\). You trade it with a
pair of symmetric bands at \(\mu \pm a\), always holding one unit:

- when \(X\) touches \(\mu - a\), go long one unit and hold until \(X\) touches \(\mu + a\);
- there, reverse to short one unit and hold until \(X\) touches \(\mu - a\) again; and so on.

Each leg therefore earns \(2a\) (in units of the spread), and each reversal costs \(c\). Ignore the first entry.
In the long run the expected profit per unit time is

$$R(a) = \frac{2a - c}{E[\tau_a]},$$

where \(\tau_a\) is the time the process takes to travel from \(\mu - a\) to \(\mu + a\) (by symmetry, a leg in either
direction takes the same time in expectation).

```
passage_time(a: float, kappa: float, sigma: float) -> float       # E[tau_a], in the time units of kappa
profit_rate(a: float, cost: float, kappa: float, sigma: float) -> float
optimal_band(cost: float, kappa: float, sigma: float) -> list     # [a*, R(a*)]
```

Compute \(E[\tau_a]\) exactly, by solving the ODE that the expected hitting time satisfies; it reduces to a
one-dimensional integral with a known special function. Then find the \(a\) that maximises \(R\).

### Example
```
passage_time(1.0, 1.0, 1.0)            -> 5.184965439133719      # pi * erfi(1)
profit_rate(1.0, 0.5, 1.0, 1.0)        -> 0.289297974616898
optimal_band(0.5, 1.0, 1.0)            -> [0.7786247197212188, 0.30770264609860337]
```

Two numbers to sanity-check against: the imaginary error function \(\mathrm{erfi}(1) = 1.6504257588\), and Dawson's
function \(F(u) = e^{-u^2}\int_0^u e^{t^2}dt\) peaks at \(u = 0.9241388730\), where \(F = 0.5410442246\).

### Constraints
- \(c > 0\); \(0.5 \le \kappa \le 60\); \(0.05 \le \sigma \le 3\); \(a\sqrt\kappa/\sigma\) and \(c\sqrt\kappa/\sigma\) at most 8 for
  `passage_time` and `profit_rate`, and \(c\sqrt\kappa/\sigma \le 16\) for `optimal_band`.
- `passage_time` and `profit_rate` are checked to a relative tolerance of \(10^{-9}\), `optimal_band` to
  \(10^{-8}\).

### What the interviewer is probing
- Can you turn a trading rule into a renewal-reward ratio, and an expected hitting time into an ODE with the right
  boundary conditions (absorbing at the target, natural at \(-\infty\))?
- Can you solve that ODE and use the symmetry of the normal distribution to simplify the result?
- Can you set up and solve the first-order condition, and explain how the optimal band moves with cost, speed and
  volatility (and why it shrinks to zero only like \(c^{1/3}\))?
