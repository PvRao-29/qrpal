---
title: Capacity Under Square-Root Impact
difficulty: Medium
order: 18
minutes: 25
tags: capacity, market impact, transaction costs, optimisation
---
A strategy that makes 6% a year on $10 million does not make 6% on $10 billion: bigger trades move prices more.
Empirically the cost of trading \(Q\) dollars of a stock is close to the **square-root law**,

$$\text{impact cost} = Q \cdot Y\sigma\sqrt{Q/V},$$

where \(V\) is the stock's daily dollar volume, \(\sigma\) its daily volatility and \(Y\) a constant of order 1. Impact
per dollar grows like \(\sqrt Q\), so total impact grows like \(Q^{3/2}\).

**Part 1.** The strategy rebalances \(m\) times a year; each rebalance trades a fraction \(\theta_i\) of AUM in stock \(i\)
(\(Q_i = \theta_iA\)). Return \(K\) such that the annual impact cost at AUM \(A\) is \(KA^{3/2}\).

```
impact_coefficient(trade_fracs: list, vols: list, volumes: list, y_coef: float, rebalances: float) -> float
```

**Part 2.** With gross alpha \(\alpha\) and linear costs \(c\) (spread and fees, both per dollar of AUM per year), the
annual dollar P&L is

$$\mathrm{net}(A) = (\alpha - c)A - KA^{3/2}.$$

Return the AUM \(A^*\) that maximises it, the P&L there, and the break-even AUM \(A_0 > 0\) where the P&L is back to zero.
`None` if \(\alpha \le c\).

```
capacity(alpha: float, linear_cost: float, k: float) -> list      # [A*, net(A*), A0]
```

### Example
```
impact_coefficient([0.25], [0.02], [1e6], 0.5, 100)   -> 0.000125
capacity(0.08, 0.02, 2e-5)                             -> [4000000.0, 80000.0, 9000000.0]
```

### Follow-up: splitting capital across strategies
You run several strategies, strategy \(i\) with net edge \(a_i\) and impact coefficient \(k_i\), and must place exactly
\(A\) dollars (\(x_i \ge 0\), \(\sum x_i = A\)) to maximise \(\sum_i (a_ix_i - k_ix_i^{3/2})\).

```
allocate(aum: float, alphas: list, ks: list) -> list

allocate(1e6, [0.1, 0.1], [1e-4, 1e-4])     -> [500000.0, 500000.0]
allocate(100, [0.1, 0.01], [1e-4, 1e-4])    -> [100.0, 0.0]
```

### Constraints
- All inputs positive except `aum` (which may be 0); \(k > 0\). Up to 200 names in Part 1, 12 strategies in the
  follow-up.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\)). Allocations span many orders of magnitude, so
  avoid subtracting nearly equal numbers.

### What the interviewer is probing
- Can you turn a per-trade impact law into a cost that scales as AUM to the 3/2 and find the P&L-maximising size
  (and see that it is not where the return on capital is highest)?
- Do you know the numbers that fall out (\(A_0 = 2.25A^*\), a third of the gross edge kept at \(A^*\)) and how capacity
  scales with volume, volatility and turnover?
- Can you solve the allocation with a Lagrange multiplier (equal marginal net alpha across funded strategies) and
  handle strategies that get nothing?
