---
title: Sliding Median
difficulty: Hard
order: 12
minutes: 40
tags: heaps, sliding window, lazy deletion
refs: Max Dama on Automated Trading, §4.8 (Toolbox: fast online algorithms) and §3.6 (Math and Logic: the median of a list)
---
A rolling median is the standard way to de-spike a noisy series: a bad print moves a rolling mean for a whole
window, and does not move a rolling median at all. Filters built on it (compare each tick with the median of the
last few hundred) sit in front of most signal pipelines. The windows are long and the series are longer, so
sorting each window is out of the question.

```
sliding_median(xs: list, window: int) -> list
```

Return the median of every **full** window of `window` consecutive values: element \(i\) of the result is the
median of `xs[i : i + window]`, so there are `len(xs) - window + 1` results (`[]` if the window is longer than the
series). For an even window the median is the mean of the two middle values. Return floats.

The whole computation must run in \(O(n \log \text{window})\).

### Example
```
xs = [5.0, 2.0, 8.0, 3.0, 9.0, 1.0]

sliding_median(xs, 3) -> [5.0, 3.0, 8.0, 3.0]     # [5,2,8] [2,8,3] [8,3,9] [3,9,1]
sliding_median(xs, 4) -> [4.0, 5.5, 5.5]          # sorted windows: 2 3 5 8 | 2 3 8 9 | 1 3 8 9
```

### Follow-up: any quantile
```
sliding_quantile(xs: list, window: int, q: float) -> list
```

For every full window return the element at index `int(q * (window - 1))` of the **sorted** window (the product
is rounded down; no interpolation). So `q = 0` is the rolling minimum, `q = 1` the rolling maximum, and `q = 0.5`
on an even window is the lower of the two middle values.

```
sliding_quantile(xs, 5, 0.75) -> [8.0, 8.0]       # index int(0.75 * 4) = 3 of [2,3,5,8,9] and of [1,2,3,8,9]
```

### Constraints
- `window` \(\ge 1\), \(0 \le q \le 1\); up to 120,000 values, with many repeats; windows up to 20,001.
- Answers are checked to a relative tolerance of \(10^{-9}\).
- Sorting every window is \(O(n \cdot \text{window} \log \text{window})\) and will not finish on the large hidden
  tests.
- Standard library only. `heapq`, `bisect` and `collections` are all available; there is no balanced tree.

### What the interviewer is probing
- The running median needs two heaps. Values now also *leave*, and a heap cannot delete from its middle. What do
  you do instead, and how do you keep the two halves the right size while some of their entries are dead?
- How do you treat equal values so that "which half is the outgoing element in" has a definite answer?
- Can you bound the memory, and compare honestly with keeping the window in a sorted list?
