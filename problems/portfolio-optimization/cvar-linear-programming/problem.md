---
title: Minimising CVaR by Linear Programming
difficulty: Hard
order: 14
minutes: 50
tags: expected shortfall, linear programming, optimisation
---
Variance treats gains and losses alike. A risk manager often cares about the tail instead: the **conditional
value at risk** (CVaR, expected shortfall) at level \(\beta\) is the average loss in the worst \(1 - \beta\) of
outcomes. With scenarios instead of a distribution, minimising it is a linear programme.

`returns` is an \(S \times n\) list: row \(s\) holds the returns of the \(n\) assets in scenario \(s\). Scenarios
are equally likely. A portfolio \(w\) loses \(L_s(w) = -\sum_i R_{si}w_i\) in scenario \(s\). With
\(k = (1 - \beta)S\), its CVaR is the average of the \(k\) largest losses, the last one counted fractionally:
sort the losses in decreasing order, \(L_{(1)} \ge L_{(2)} \ge \dots\), and

$$\text{CVaR}_\beta(w) = \frac{1}{k}\Big(\sum_{j=1}^{\lfloor k\rfloor} L_{(j)} + (k - \lfloor k\rfloor)\,L_{(\lfloor k\rfloor + 1)}\Big)$$

(the second term is absent when \(k\) is a whole number). Equivalently
\(\text{CVaR}_\beta(w) = \min_z\; z + \frac1k\sum_s \max(L_s(w) - z, 0)\).

Find the long-only, fully invested portfolio (\(w_i \ge 0\), \(\sum_i w_i = 1\)) with the smallest CVaR. Set it
up as a linear programme and solve it with a simplex method you write yourself (or another exact method: no
grid search, no subgradient descent, which cannot reach the tolerance).

```
portfolio_cvar(weights: list, returns: list, beta: float) -> float
min_cvar(returns: list, beta: float) -> dict          # {"cvar": float, "weights": [...]}
```

### Example
```
portfolio_cvar([1.0], [[0.02], [-0.05], [0.01], [-0.03], [0.04]], 0.7)   -> 0.043333    # (0.05 + 0.5 * 0.03) / 1.5
min_cvar([[0.02, -0.01], [-0.01, 0.02]], 0.5)                          -> {"cvar": -0.005, "weights": [0.5, 0.5]}
min_cvar([[0.01, 0.02], [-0.04, -0.03], [0.03, 0.035], [-0.02, -0.01]], 0.5)
                                                                       -> {"cvar": 0.02, "weights": [0.0, 1.0]}
```
In the second line the two assets are mirror images: half in each locks in a gain of 0.5% in both scenarios, so
the "worst half" of outcomes is a gain.

### Follow-up: a return target
Add the constraint that the average return over the scenarios is at least `target`. Return `None` if no
long-only portfolio reaches it.

```
min_cvar_target(returns: list, beta: float, target: float) -> dict
```

### Constraints
- \(1 \le n \le 4\), \(2 \le S \le 25\), \(0 < \beta < 1\) with \(k = (1 - \beta)S \le S\). Returns have at most
  four decimals.
- The tests are built so that the optimal weights are unique.
- CVaR and weights are checked to a relative tolerance of \(10^{-8}\) (absolute \(10^{-10}\)).

### What the interviewer is probing
- Can you linearise \(\max(\cdot, 0)\) with auxiliary variables and justify the \(\min_z\) representation of CVaR
  (the minimising \(z\) is the VaR)?
- Can you put an LP into a form with a feasible starting basis, run the simplex method, and avoid cycling?
- Do you understand why CVaR is convex (an average of the largest losses is a maximum of linear functions) while
  VaR is not, and why the optimum tends to equalise the worst losses?
