---
title: Allocation at the Optimum
difficulty: Hard
order: 23
minutes: 45
tags: inequalities, kkt, stratified sampling
---
Three allocation problems whose optimum you can prove with an inequality, then compute exactly.

**1. Splitting a total.** Write the integer `total` as a sum of exactly `parts` positive integers so that their product is
as large as possible. Return that product (exact), or `None` if `parts` \(< 1\) or `parts` \(>\) `total`.

```
split_max_product(total: int, parts: int) -> int | None
```

**2. Neyman allocation with capacity limits.** You estimate a portfolio-level average by sampling from \(n\) strata
(desks, sectors, venues). Taking \(x_i\) units of effort in stratum \(i\) leaves an error variance \(c_i / x_i\) for that
stratum, and the total variance is \(\sum_i c_i/x_i\). You have a budget \(\sum_i x_i = B\), and stratum \(i\) can absorb at most \(u_i\) units.
Effort is divisible (\(x_i\) real, \(0 < x_i \le u_i\)). Return `[minimum total variance, [x_1, ..., x_n]]`, or `None` if the
caps make the budget impossible to spend (\(\sum u_i < B\)).

```
min_cost_capped(costs: list, budget: float, caps: list) -> list | None
```

**3. Whole units.** Now every \(x_i\) must be a positive integer (each stratum gets at least one unit), \(\sum x_i = B\), no caps.
Return the minimum total variance, or `None` if \(B < n\).

```
min_cost_integer(costs: list, budget: int) -> float | None
```

### Example
```
split_max_product(10, 3)                               -> 36       # 3 x 3 x 4
min_cost_capped([1, 4, 9], 6, [10, 10, 10])            -> [6.0, [1.0, 2.0, 3.0]]
min_cost_capped([1, 4, 9], 6, [10, 10, 2])             -> [6.75, [1.3333..., 2.6666..., 2.0]]
min_cost_capped([1, 4], 10, [3, 3])                    -> None
min_cost_integer([100, 1, 1], 10)                      -> 14.5     # x = (8, 1, 1)
min_cost_integer([5], 7)                               -> 0.714285...
```

### Constraints
- `split_max_product`: \(1 \le\) `total` \(\le 8000\), any integer `parts`. Exact integer.
- `min_cost_capped`: \(1 \le n \le 10^4\), costs in \([10^{-3}, 10^6]\), caps in \((0, 10^9]\), \(0 < B \le 10^{12}\). The optimum is unique;
  every number is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\)).
- `min_cost_integer`: \(1 \le n \le 10^4\), costs in \([1, 10^6]\), \(1 \le B \le 10^{12}\). Relative tolerance \(10^{-9}\). Handing out
  the units one at a time cannot finish at \(B = 10^{12}\).

### What the interviewer is probing
- Can you prove the optimum (AM-GM by an exchange argument; Cauchy-Schwarz for \(\sum c_i/x_i\)) rather than guess it?
- With caps: do you know what the KKT conditions say (equal marginal value for the unconstrained strata), and can
  you find the multiplier without a generic solver?
- With integers: why is a greedy on marginal gains exact here, and how do you make it fast when \(B\) is huge?
