---
title: The Best Split
difficulty: Medium
order: 8
minutes: 25
timeout: 10
tags: trees, variance reduction, prefix sums
refs: Max Dama on Automated Trading, §4.8 (Toolbox: separate regressions on subsets of the data) and §4.9 (Machine Learning: nonlinear methods on the voodoo spectrum); MIT Quant Bible, §4.1 (nearest neighbours, the other local-average method)
---
A regression tree is built from one move, repeated: take one feature, pick a threshold, and predict a separate
constant on each side. This problem is that move.

`x` holds one numeric feature for \(n\) rows and `y` their targets. A **split at threshold \(t\)** sends row \(i\)
to the left if \(x_i < t\) and to the right if \(x_i \ge t\). Each side predicts the mean of its own targets, so the
cost of the split is the total within-side sum of squared errors

$$\mathrm{SSE}(t) = \sum_{i:\, x_i < t} (y_i - \bar y_L)^2 \;+\; \sum_{i:\, x_i \ge t} (y_i - \bar y_R)^2 .$$

**Candidate thresholds.** Sort the *distinct* values of `x`: \(v_1 < v_2 < \dots < v_m\). The candidates are the
\(m - 1\) midpoints \((v_j + v_{j+1})/2\). Rows with equal `x` therefore always land on the same side, and both
sides are never empty.

Return `[threshold, sse]` for the candidate with the smallest SSE. If several candidates tie exactly, return the
**smallest threshold**. If `x` has fewer than two distinct values there is nothing to split on: return `None`.

```
best_split(x: list, y: list) -> list
```

### Example
```
best_split([1, 2, 3, 4], [1, 1, 5, 5]) -> [2.5, 0.0]       # a perfect step
best_split([3, 1, 2], [5, 1, 2])       -> [2.5, 0.5]       # rows come unsorted
best_split([1, 1, 2, 2], [0, 4, 1, 9]) -> [1.5, 40.0]      # one candidate only: 8 on the left + 32 on the right
best_split([1, 2, 3], [0, 1, 0])       -> [1.5, 0.5]       # 1.5 and 2.5 tie; the smaller wins
best_split([2, 2, 2], [1, 5, 9])       -> None
```
In the second call the candidates are 1.5 (left \(\{1\}\), right \(\{2, 5\}\), SSE 4.5) and 2.5 (left
\(\{1, 2\}\), right \(\{5\}\), SSE 0.5).

### Follow-up: how much did the split buy?
Before the split the node predicts the mean of all its targets, at a cost of \(\sum_i (y_i - \bar y)^2\). Return the
reduction achieved by the best split: that cost minus the SSE of `best_split`. If no split exists, return `0.0`.

```
split_gain(x: list, y: list) -> float
```

```
split_gain([1, 2, 3, 4], [1, 1, 5, 5]) -> 16.0
split_gain([3, 1, 2], [5, 1, 2])       -> 8.166667
split_gain([2, 2, 2], [1, 5, 9])       -> 0.0
```

### Constraints
- \(1 \le n \le 200{,}000\). Re-scanning the rows for every candidate is \(O(n^2)\) and will not finish the
  largest hidden tests inside the 10-second limit; \(O(n \log n)\) is required.
- Numbers are checked to a relative tolerance of \(10^{-6}\), or \(10^{-9}\) absolute where the answer is zero.
- Rounding never decides a test: where candidates tie, the data are small integers and the tie is exact;
  otherwise the best candidate wins by a clear margin.

### What the interviewer is probing
- Do you see what makes one pass enough: which running totals let you score a candidate in \(O(1)\)?
- Can you turn "minimise the within-side squared error" into "maximise something simpler", and say what the gain
  is in terms of the two side means?
- Do you handle repeated feature values and the tie rule without special-casing your way into a bug?
- A split always has non-negative gain, even on pure noise. What does that imply for a tree grown greedily on
  low-signal data?
