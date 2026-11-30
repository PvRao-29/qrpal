---
title: Ranking the Cross-Section
difficulty: Easy
order: 6
minutes: 10
tags: cross-sectional, ranks, market neutral
---
A cross-sectional signal compares stocks with each other on the same day. Raw scores have outliers and arbitrary
scale, so the first step is usually to rank them and turn the ranks into long-short weights.

```
average_ranks(values: list) -> list
rank_weights(values: list) -> list
```

`values[i]` is stock \(i\)'s score today, or `None` if it has none.

- `average_ranks`: rank the present values from 1 (smallest) to \(n\) (largest), where \(n\) is the number of present
  values. Tied values all get the **average** of the ranks they span: `[1, 2, 2, 3]` has ranks `[1, 2.5, 2.5, 4]`.
  Missing values get `None`.
- `rank_weights`: subtract the mean rank \((n+1)/2\) from each rank, then divide by the sum of the absolute values
  of these centred ranks. The weights then sum to 0 and their absolute values sum to 1. Missing names get `0.0`.
  Return `None` if every centred rank is 0 (fewer than two present values, or all of them tied).

### Example
```
values = [0.5, -1.2, 0.5, 2.0, None, 0.1]
average_ranks(values)  -> [3.5, 1.0, 3.5, 5.0, None, 2.0]
rank_weights(values)   -> [0.0833, -0.3333, 0.0833, 0.3333, 0.0, -0.1667]    # centred 0.5, -2, 0.5, 2, -1 over 6
```

### Follow-up: neutral within each industry
A raw signal is often mostly an industry bet (every bank scores high on the same day). Subtracting each industry's
average removes it.

```
demean_by_group(values: list, groups: list) -> list
```

`groups[i]` is stock \(i\)'s industry label (a string). Return each present value minus the mean of the **present**
values in its group; `None` stays `None`. A group with a single present value gives `0.0` for it.

```
demean_by_group([1, 2, 3, 6, None, 5], ["tech", "fin", "tech", "fin", "tech", "energy"])
    -> [-1.0, -2.0, 1.0, 2.0, None, 0.0]
```

### Constraints
- Up to 2000 names; scores have at most 4 decimals. Ties are exact (equal floats).
- Ranks (integers or halves), weights and demeaned values are checked to a relative tolerance of
  \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you rank with ties averaged, in \(O(n \log n)\), and handle missing data without letting it shift the ranks?
- Do you see why ranking makes a signal robust (only the order matters) and what you throw away by doing it?
- Do you know what demeaning buys you: dollar neutrality overall, or neutrality within each industry?
