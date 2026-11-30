---
title: Allocation with Caps
difficulty: Hard
order: 14
minutes: 45
tags: optimisation, lagrange multipliers, kkt
refs: Zhou, ch. 3.4 (Lagrange multipliers); Zhou, ch. 6.4 (Portfolio optimization)
---
You have a fixed amount of capital to spread over \(n\) strategies. Strategy \(i\) earns \(a_i \sqrt{x_i}\) on
capital \(x_i\): returns diminish as you scale up, the way they do when your own trading moves the price. Each
strategy also has a capacity limit \(\text{cap}_i\) that you may not exceed. All the capital must be deployed.

$$\text{maximise } \sum_{i=1}^{n} a_i \sqrt{x_i} \qquad \text{subject to} \qquad \sum_{i=1}^{n} x_i = \text{budget},
\qquad 0 \le x_i \le \text{cap}_i .$$

Return the optimal allocation, in the same order as the inputs, or `None` if the budget is larger than the sum of
the caps (it cannot all be deployed). The optimum is unique.

```
allocate(a: list, caps: list, budget: float) -> list
```

### Example
```
allocate([3, 2, 1], [10, 10, 10], 7)  -> [4.5, 2.0, 0.5]     # no cap binds
allocate([3, 2, 1], [1, 10, 10], 9)   -> [1.0, 6.4, 1.6]     # one cap binds
allocate([3, 2, 1], [1, 3, 10], 9)    -> [1.0, 3.0, 5.0]     # two caps bind
allocate([1, 2], [3, 4], 7)           -> [3.0, 4.0]          # everything is full
allocate([1, 2], [3, 4], 7.5)         -> None
```

Look at the second and third lines together. In the second, strategy 2 holds 6.4. Lower its cap to 3 and it is
capped as well, even though the unconstrained solution would have given it only \(9 \cdot \tfrac{4}{14} = 2.57\),
comfortably below 3. Which strategies end up capped is not something you can read off the unconstrained answer.

### Follow-up: what is one more unit of capital worth?
Let \(V(B)\) be the maximum total earnings with budget \(B\). Return \(dV/dB\) at the given budget. It is defined
for \(0 < \text{budget} < \sum_i \text{cap}_i\); return `None` outside that range.

```
marginal_value(a: list, caps: list, budget: float) -> float
```

```
marginal_value([3, 2, 1], [10, 10, 10], 7)  -> 0.7071067811...
marginal_value([3, 2, 1], [1, 3, 10], 9)    -> 0.2236067977...
marginal_value([1, 2], [3, 4], 7)           -> None
```

### Constraints
- \(1 \le n \le 10^{5}\), \(a_i > 0\), \(\text{cap}_i \ge 0\), \(\text{budget} \ge 0\).
- Whenever the budget equals the sum of the caps in a test, all the numbers involved are small integers, so the
  comparison is exact.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)), element by element.

### What the interviewer is probing
- Can you extend the Lagrange condition to inequality constraints and say what it becomes at a binding cap?
- Do you find a correct procedure for deciding which caps bind, and can you argue that it terminates with the
  optimum rather than something that merely satisfies the constraints?
- Can you interpret the multiplier, and say which coordinates determine it?
