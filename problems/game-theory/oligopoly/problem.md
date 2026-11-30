---
title: Competing on Quantity, Price and Timing
difficulty: Medium
order: 9
minutes: 25
tags: oligopoly, nash equilibrium, subgame perfection
---
Firms sell one identical good. The market price at total output \(Q\) is \(P(Q) = \max(0,\ a - bQ)\) (equivalently,
demand at price \(p < a\) is \((a - p)/b\)). Firm \(i\) produces at a constant cost \(c_i\) per unit, with no fixed
cost, and maximises its profit. Each function returns a dict:

```
{"quantities": [q_1, ..., q_n], "price": p, "profits": [pi_1, ..., pi_n]}
```

**Cournot.** All firms choose quantities \(q_i \ge 0\) at the same time. Return the Nash equilibrium (it is unique).
A firm too costly to compete produces 0.
```
cournot(a: float, b: float, costs: list) -> dict
```

**Bertrand.** Firms name prices at the same time; buyers go to the cheapest, splitting equally between firms tied at
the lowest price, and buy \((a - p)/b\) in all. Use the standard limit convention: if one firm has the strictly
lowest cost \(c_1\) and the next lowest is \(c_2\), it charges \(\min(c_2, (a + c_1)/2)\) and serves the whole market;
if two or more firms share the lowest cost, they all charge it and split the market. With one firm, it charges the
monopoly price.
```
bertrand(a: float, b: float, costs: list) -> dict
```

**Stackelberg.** A leader (cost `leader_cost`) chooses its quantity first; the follower (cost `follower_cost`) sees it
and best-responds. Return the subgame-perfect outcome with quantities and profits in the order [leader, follower]. If
two leader quantities give the leader the same profit, it chooses the smaller one.
```
stackelberg(a: float, b: float, leader_cost: float, follower_cost: float) -> dict
```

### Example
```
cournot(100, 1, [10, 20, 30])   -> {"quantities": [30, 20, 10], "price": 40, "profits": [900, 400, 100]}
cournot(100, 1, [10, 10, 80])   -> {"quantities": [30, 30, 0], "price": 40, "profits": [900, 900, 0]}
bertrand(100, 1, [10, 20])      -> {"quantities": [80, 0], "price": 20, "profits": [800, 0]}
stackelberg(100, 1, 10, 10)     -> {"quantities": [45, 22.5], "price": 32.5, "profits": [1012.5, 506.25]}
```

### Constraints
- \(a > 0\), \(b > 0\), \(1 \le n \le 8\), costs \(\ge 0\). Every test has \(a\) above the lowest cost except where
  stated (then nobody produces and the price is \(a\)).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\)).

### What the interviewer is probing
- Can you write each firm's best response and solve the system, including the case where a firm drops out?
- Do you see why Bertrand with equal costs gives price equal to cost even with two firms (the Bertrand paradox),
  while Cournot keeps a markup that shrinks as \(n\) grows?
- In Stackelberg, do you solve backwards (the follower's reaction first), and notice when the leader should produce
  enough to keep the follower out?
