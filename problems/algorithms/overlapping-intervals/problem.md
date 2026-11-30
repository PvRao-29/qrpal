---
title: Overlapping Positions
difficulty: Medium
order: 10
minutes: 20
tags: sorting, sweep line, intervals
refs: Max Dama on Automated Trading, §7.6 (Practical Transaction Costs: the number of positions on at once sets the capital needed); Palomar, Backtesting Portfolios (purged k-fold: labels that overlap in time)
---
Every position in a backtest has a holding period `[entry, exit]`. Two questions come up constantly:

1. **When was I in the market at all?** Merge the holding periods into disjoint blocks.
2. **How many positions were open at once, at the worst moment?** That is the peak number of concurrent bets: it
   sets how much capital the strategy needs, and it tells you that 500 trades are not 500 independent bets if
   forty of them were always on together.

Each interval is a pair `[start, end]` of integers with `start <= end`. Intervals are **closed**: a position
held over `[1, 4]` and another over `[4, 6]` are both open at time 4.

```
merge_intervals(intervals: list) -> list
```

Return the union of the intervals as a list of disjoint closed intervals, sorted by start. Intervals that
overlap **or touch** (share at least one point) are merged; `[1, 2]` and `[3, 4]` share no point and stay
separate. The input is in no particular order.

### Example
```
merge_intervals([[8, 9], [1, 4], [2, 3], [4, 6], [3, 5], [12, 15], [9, 9]])
    -> [[1, 6], [8, 9], [12, 15]]
```

### Follow-up: peak concurrency
```
max_overlap(intervals: list) -> int
```

Return the largest number of intervals that all contain one common point (0 for an empty list). On the example
above the answer is 3: at time 3 the positions `[1, 4]`, `[2, 3]` and `[3, 5]` are all open.

```
max_overlap([[1, 4], [4, 6]])           -> 2     # both are open at time 4
max_overlap([[1, 2], [3, 4], [5, 6]])   -> 1
```

### Constraints
- Up to 150,000 intervals; endpoints are integers between 0 and \(10^7\); zero-length intervals such as `[9, 9]`
  are allowed.
- Comparing every interval with every other is \(O(n^2)\) and will not finish. Aim for \(O(n \log n)\).

### What the interviewer is probing
- Do you sort first, and can you say why sorting by start makes one linear sweep enough?
- For the count: do you turn intervals into +1 / -1 events and get the order of simultaneous events right?
- Are your boundary conventions (closed versus half-open) deliberate rather than accidental?
