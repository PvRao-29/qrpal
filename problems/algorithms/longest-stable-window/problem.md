---
title: Longest Stable Window
difficulty: Hard
order: 14
minutes: 35
tags: monotonic deque, two pointers, sliding window
refs: MIT Quant Bible, §7.3 (a running minimum over a window, the building block used here)
---
A price that stays inside a narrow band for a long time is a regime of its own: a consolidation before a
breakout, a quiet stretch in which to calibrate a noise estimate, a period when a mean-reversion model is
allowed to trade. Given a tick series, find the longest such stretch.

`prices` are integers (prices in ticks). A contiguous run `prices[i..j]` is **stable** if

$$\max(\text{prices}[i..j]) - \min(\text{prices}[i..j]) \le \text{limit}.$$

```
longest_stable(prices: list, limit: int) -> int
```

Return the number of ticks in the longest stable run (0 for an empty series). It must run in \(O(n)\).

### Example
```
longest_stable([10, 12, 11, 15, 14, 13, 13, 16], 2) -> 4
```
The run `15, 14, 13, 13` has range 2. Extending it either way breaks the limit: `11, 15` on the left has range 4
and `13, 16` on the right has range 3. The run `10, 12, 11` is stable too, but shorter.

### Follow-up: where
```
longest_stable_range(prices: list, limit: int) -> list
```

Return `[start, end]`, the inclusive indices of the longest stable run. If several runs share the longest
length return the one that starts **first**. Return `None` for an empty series.

```
longest_stable_range([10, 12, 11, 15, 14, 13, 13, 16], 2) -> [3, 6]
longest_stable_range([1, 2, 9, 10], 1)                    -> [0, 1]     # [2, 3] is just as long but starts later
```

### Constraints
- Up to 200,000 prices; `limit` \(\ge 0\). A single price is a stable run of length 1.
- The large hidden tests have stable runs tens of thousands of ticks long. Restarting from every possible start
  and extending until the range breaks is quadratic there and will not finish.
- Being inside the band is about the whole run, not its endpoints: `1, 2, 3, 4, 5, 6` with `limit = 2` has no
  stable run longer than 3 although no single step is larger than 1.

### What the interviewer is probing
- Do you spot the monotonicity that makes a two-pointer window valid: shrinking a stable run keeps it stable?
- The window needs its current max and min after every move at either end. Which structure gives that in
  \(O(1)\) amortised?
- Can you argue the \(O(n)\) bound even though both loops are nested?
