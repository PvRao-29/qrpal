---
title: How Fast to Trade
difficulty: Medium
order: 7
minutes: 20
tags: execution, market impact, optimisation, regression
refs: Max Dama on Automated Trading, §7.2 (Slicing Up Orders), §7.3 (Alpha Loss), §7.4 (Execution Shortfall), §7.5 (Capacity) and §7.7 (Extra: Measuring Impact)
---
You have a signal and a position to build. Trade quickly and you push the price against yourself (liquidity
impact). Trade slowly and the move you were trying to capture happens before you are in (alpha loss). The
execution shortfall is the sum of the two, and the question is how long to take.

Take the simplest model. Spreading the order over a duration \(T > 0\) costs

$$\text{shortfall}(T) = \frac{a}{T} + b\,T, \qquad a, b > 0,$$

that is, an impact cost \(a/T\) (trade half as fast and you pay half the impact) plus an alpha loss \(bT\)
(the edge leaks away at a steady rate while you wait).

```
optimal_duration(a: float, b: float) -> float     # the T that minimises the shortfall
min_shortfall(a: float, b: float) -> float        # the shortfall at that T
```

### Example
```
optimal_duration(100, 4)  -> 5.0
min_shortfall(100, 4)     -> 40.0
```

### Follow-up 1: measured curves
In practice you estimate the two costs at a handful of candidate durations and add the curves. `impact[i]` and
`alpha_loss[i]` are the two costs of the \((i+1)\)-th shortest duration; the lists have equal length.

```
best_duration(impact: list, alpha_loss: list) -> int
```

Return the **1-based** position of the duration with the smallest total cost. Ties go to the shortest duration
(the smallest position).

```
best_duration([10, 9, 8, 6, 5, 4, 2, 1, 1], [1, 2, 3, 4, 5, 6, 7, 8, 9])  -> 7
# totals: 11, 11, 11, 10, 10, 10, 9, 9, 10. The 7th and 8th tie at 9.
```

### Follow-up 2: the shape of impact
Measured price impact grows with trade size roughly as a power law, \(\text{impact} \approx c \cdot
\text{size}^{\beta}\), with \(\beta\) well below 1: a trade 100 times larger moves the price far less than 100
times as much. Given the average impact measured in several size buckets, estimate \(\beta\) as the slope of
the ordinary least-squares line (with an intercept) of \(\log(\text{impact})\) on \(\log(\text{size})\).

```
impact_exponent(sizes: list, impacts: list) -> float
```

Return `None` if the slope is undefined (fewer than two distinct sizes).

```
impact_exponent([1, 4, 16, 64], [3, 6, 12, 24])       -> 0.5          # a perfect square-root law
impact_exponent([0.05, 20], [0.00001, 0.00025])       -> 0.53724...   # ln 25 / ln 400
```

### Constraints
- \(a, b > 0\).
- The cost lists hold between 1 and \(10^4\) non-negative integers each, so ties are exact.
- `sizes` and `impacts` have the same length (up to \(10^4\)) and every entry is strictly positive.
- Floats are checked to a relative tolerance of \(10^{-9}\); `best_duration` must match exactly.

### What the interviewer is probing
- Do you find the minimum where the impact saved by waiting a little longer equals the alpha lost, and notice
  that the two costs are equal there?
- Can you say how the answer scales: four times the urgency means half the time and twice the cost?
- Do you know that a power-law exponent is a slope on log-log axes, and that the base of the logarithm does not
  matter?
