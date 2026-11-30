---
title: Allocation with a Budget
difficulty: Medium
order: 10
minutes: 20
tags: optimisation, lagrange multipliers
refs: Zhou, ch. 3.4 (Lagrange multipliers)
---
Optimising under a constraint is the daily business of portfolio construction: do the best you can, given that
the weights must add up to something. The tool is the Lagrange multiplier. Solve two classic cases in closed
form.

**Log utility.** You buy quantities \(x_1, \dots, x_n > 0\) of \(n\) goods at prices \(p_i > 0\) with a total
budget \(B > 0\). Your payoff is \(\sum_i a_i \ln x_i\) with weights \(a_i > 0\).

$$\text{maximise } \sum_{i=1}^{n} a_i \ln x_i \qquad \text{subject to} \qquad \sum_{i=1}^{n} p_i x_i = B.$$

Return the optimal quantities, in the same order as the inputs.

```
log_allocation(a: list, p: list, budget: float) -> list
```

### Example
```
log_allocation([1, 1], [1, 2], 12)       -> [6.0, 3.0]
log_allocation([3, 1], [1, 1], 8)        -> [6.0, 2.0]
log_allocation([2, 1, 1], [1, 2, 4], 8)  -> [4.0, 1.0, 0.5]
```

### Follow-up: the multiplier, and a minimum-variance mix
**Shadow price.** Let \(V(B)\) be the maximum payoff in the problem above as a function of the budget. Return
\(dV/dB\), the value of one more unit of budget, which is also the Lagrange multiplier of the budget constraint.

```
shadow_price(a: list, p: list, budget: float) -> float
```

**Minimum variance.** You combine \(n\) **uncorrelated** assets with standard deviations \(s_i > 0\) using
weights \(w_i\) that sum to 1 (weights may be any real numbers; they turn out to be positive). The variance of
the mix is \(\sum_i s_i^2 w_i^2\).

$$\text{minimise } \sum_{i=1}^{n} s_i^2 w_i^2 \qquad \text{subject to} \qquad \sum_{i=1}^{n} w_i = 1.$$

```
min_variance_weights(sds: list) -> list
```

```
shadow_price([2, 1, 1], [1, 2, 4], 8)  -> 0.5
min_variance_weights([0.1, 0.2])       -> [0.8, 0.2]
min_variance_weights([0.3, 0.3, 0.3])  -> [0.3333..., 0.3333..., 0.3333...]
```

### Constraints
- \(1 \le n \le 1000\); all of \(a_i, p_i, s_i, B\) are positive.
- Answers are checked to a relative tolerance of \(10^{-9}\), element by element.

### What the interviewer is probing
- Can you write the Lagrangian, take the first-order conditions and eliminate the multiplier?
- Do you notice the structure of the answer (what share of the budget each good gets, and what it does not
  depend on)?
- Can you say what the multiplier *means*, not just compute it?
