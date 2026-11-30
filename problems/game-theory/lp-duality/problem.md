---
title: Certifying an LP Optimum
difficulty: Medium
order: 6
minutes: 25
tags: lp duality, complementary slackness, simplex method
---
A linear program in standard form:

$$\text{maximise } c^\top x \quad \text{subject to} \quad A x \le b,\ x \ge 0,$$

with \(A\) of shape \(m \times n\) and \(b \ge 0\) (so \(x = 0\) is feasible). Its **dual** is

$$\text{minimise } b^\top y \quad \text{subject to} \quad A^\top y \ge c,\ y \ge 0.$$

**Part 1.** Return the optimal value, or `None` if the objective is unbounded above.

```
lp_max(c: list, A: list, b: list) -> float
```

**Part 2.** Someone hands you a candidate `x`. Decide whether it is optimal **without solving the LP**: use
complementary slackness to find the only dual vector \(y\) that could prove it optimal, then check that \(y\) is
dual feasible. Return \(y\) (a list of \(m\) numbers) if `x` is feasible and optimal, `None` otherwise.

```
dual_certificate(c: list, A: list, b: list, x: list) -> list
```

Every candidate in the tests is either infeasible or a **nondegenerate vertex**: exactly \(n\) of the \(m + n\)
inequalities (the rows of \(Ax \le b\) and the \(n\) constraints \(x_j \ge 0\)) hold with equality, and those \(n\)
are linearly independent. Treat a constraint as holding with equality, and a component of `x` as zero, when it does
so within \(10^{-9}\).

### Example
```
c = [3, 5]; A = [[1, 0], [0, 2], [3, 2]]; b = [4, 12, 18]
lp_max(c, A, b)                          -> 36.0
dual_certificate(c, A, b, [2, 6])        -> [0.0, 1.5, 1.0]      # b.y = 18 + 18 = 36 = c.x
dual_certificate(c, A, b, [4, 3])        -> None                 # a vertex, but not the best one
lp_max([1, 1], [[1, -1]], [1])           -> None                 # unbounded
```
At \(x = (2, 6)\) the first constraint is slack (\(2 < 4\)), so \(y_0 = 0\). Both \(x_j > 0\), so both dual
constraints are tight: \(y_0 + 3y_2 = 3\) and \(2y_1 + 2y_2 = 5\), giving \(y_2 = 1\), \(y_1 = 3/2\).

### Constraints
- \(1 \le m, n \le 5\); entries of `A`, `b` and `c` are integers or short decimals with absolute value at most 50.
- The value and \(y\) are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\)).

### What the interviewer is probing
- Can you write down the dual of an LP and state weak and strong duality?
- Do you know complementary slackness (a slack primal constraint has a zero dual price; a positive primal variable
  has a tight dual constraint) and use it to certify optimality with one small linear solve?
- Can you read the dual prices as shadow prices: what one more unit of each resource is worth?
