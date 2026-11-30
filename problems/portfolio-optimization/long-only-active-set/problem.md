---
title: Long-Only Mean–Variance by Active Set
difficulty: Medium
order: 6
minutes: 30
tags: active set, kkt, mean-variance
---
Most funds cannot short. With expected returns \(\mu\) (`mu`), covariance \(\Sigma\) (`cov`, positive definite)
and risk aversion \(\gamma > 0\) (`risk_aversion`), find

$$\max_w\; \mu^\top w - \frac{\gamma}{2}\,w^\top\Sigma w \qquad \text{subject to} \qquad \mathbf 1^\top w = 1,\quad w_i \ge 0 .$$

The objective is strictly concave, so the answer is unique. Without the sign constraints it has a closed form;
with them, you have to find out which assets end up at zero. Do it with an **active-set method**: guess the set of
assets held at zero, solve the equality-constrained problem on the rest, and use the KKT conditions to decide
which guess to change. Checking all \(2^n\) subsets is not an algorithm; it is what the grader's oracle does.

```
long_only_weights(mu: list, cov: list, risk_aversion: float) -> list
```

### Example
```
long_only_weights([0.08, 0.10], [[0.04, 0], [0, 0.09]], 4)    -> [0.653846, 0.346154]    # nothing binds
long_only_weights([0.10, 0.02], [[0.04, 0], [0, 0.04]], 1)    -> [1.0, 0.0]              # unconstrained would be (1.5, -0.5)
```

### Follow-up: the multipliers
At the optimum, the KKT conditions hold with a budget multiplier \(\lambda\) and bound multipliers \(\nu_i \ge 0\):

$$\mu - \gamma\Sigma w - \lambda\mathbf 1 + \nu = 0, \qquad \nu_i w_i = 0 .$$

Return them. \(\lambda\) is the utility gained per extra unit of budget; \(\nu_i\) is how much asset \(i\)'s expected
return would have to rise before you would hold any of it. Both are unique. Report \(\nu_i = 0\) for every held
asset.

```
kkt_multipliers(mu: list, cov: list, risk_aversion: float) -> dict    # {"budget": float, "bounds": [...]}
```
```
kkt_multipliers([0.10, 0.02], [[0.04, 0], [0, 0.04]], 1)   -> {"budget": 0.06, "bounds": [0.0, 0.04]}
```

### Constraints
- \(1 \le n \le 8\); `cov` is exactly symmetric with smallest eigenvalue at least \(10^{-4}\) times its largest.
- Some tests are degenerate: an asset sits exactly at zero with \(\nu_i = 0\) (it is on the edge of entering).
- Weights and multipliers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-11}\)).

### What the interviewer is probing
- Can you write the KKT conditions for a QP with an equality and bound constraints, and interpret the
  multipliers?
- Do you know that you cannot get the long-only answer by clipping the unconstrained one and renormalising?
- Can you describe an active-set step (the ratio test, which constraint to drop) and argue it terminates?
