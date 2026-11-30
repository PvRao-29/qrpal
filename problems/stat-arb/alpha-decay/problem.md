---
title: Alpha Decay and the Holding Period
difficulty: Medium
order: 13
minutes: 20
tags: alpha decay, holding period, transaction costs
---
A signal is most informative right after you compute it and fades as the market absorbs it. Say a position taken on
a fresh signal earns expected return at rate

$$\alpha(t) = \alpha_0\,e^{-t/\tau}$$

per unit of time, \(t\) after the signal was formed (\(\tau\) is the decay time). You run the strategy by rebalancing
every \(H\): each rebalance replaces the old signal with a fresh one and costs \(c\) (per unit of position, all trading
costs of one rebalance), and between rebalances you hold. The long-run net alpha per unit time is

$$g(H) = \frac{1}{H}\Big(\int_0^H \alpha(t)\,dt - c\Big).$$

```
optimal_holding(alpha0: float, tau: float, cost: float) -> list     # [H*, g(H*)]
```

Return the holding period that maximises \(g\) and the value there. Return `None` if no holding period has
\(g(H) > 0\).

### Example
```
optimal_holding(0.01, 5.0, 0.013212055882855767)   -> [5.0, 0.0036787944117144234]      # H* = tau, g = alpha0 / e
optimal_holding(0.01, 5.0, 0.05)                    -> None
```

### Follow-up: whole periods
In a daily strategy you can only hold a whole number of days. The signal earns \(\alpha_0\rho^{\,l-1}\) on day
\(l = 1, 2, \dots\) after it is formed (\(0 < \rho < 1\)), each rebalance costs \(c\), and

$$g(H) = \frac{1}{H}\Big(\sum_{l=1}^{H}\alpha_0\rho^{\,l-1} - c\Big), \qquad H = 1, 2, 3, \dots$$

```
best_rebalance_period(alpha0: float, rho: float, cost: float) -> list    # [H, g(H)]
```

Return the best \(H\) and its net alpha per day. If two periods tie, return the shorter. `None` if no \(H\) has
\(g(H) > 0\). Your answer must not depend on searching every \(H\) up to some cap: with \(\rho = 0.995\) the best
period can be in the hundreds.

```
best_rebalance_period(1.0, 0.5, 1.0)    -> [2, 0.25]           # g(1) = 0, g(2) = g(3) = 0.25, g(4) = 0.219
```

### Constraints
- All inputs positive; \(0.2 \le \rho \le 0.995\). Costs go down to \(10^{-12}\) of \(\alpha_0\tau\) and up to just
  below it.
- No test has two whole periods within \(10^{-12}\) (relative) of each other except exact ties like the example.
- Checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you write net alpha per unit time as a function of the holding period and find its maximum (the first-order
  condition says: hold until the alpha still coming in equals the average net alpha so far)?
- Can you solve the resulting transcendental equation accurately, including for tiny costs, where the obvious
  expression cancels?
- Do you see why the best whole period is next to the continuous optimum, and when nothing is worth trading?
