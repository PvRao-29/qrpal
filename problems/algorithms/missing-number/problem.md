---
title: The Dropped Packet
difficulty: Easy
order: 1
minutes: 10
tags: running aggregates, constant space, complexity
refs: Bester, Interview Primer, question 7 (and 7.a for several missing numbers); Max Dama on Automated Trading, §3.6 (Math and Logic)
---
A market-data feed stamps its messages with sequence numbers \(1, 2, \dots, n\). They reach you over a transport
that reorders them and, today, lost exactly one. Before you trust the day's data you need to know which message
to ask for again.

`nums` holds every integer from 1 to `n` except one, in arbitrary order. Return the one that is absent.

```
missing(nums: list, n: int) -> int
```

Do it in \(O(n)\) time and \(O(1)\) extra space: one pass over the data, no sort, no set, no copy.

### Example
```
missing([3, 1, 5, 2], 5) -> 4
missing([2, 3], 3)       -> 1
missing([], 1)           -> 1     # the only message is the one that was lost
```

### Follow-up: two dropped packets
Now exactly two numbers are absent. Return them in ascending order, still in \(O(n)\) time and \(O(1)\) extra
space.

```
two_missing(nums: list, n: int) -> list      # [smaller, larger]
```

```
two_missing([4, 1, 6, 3], 6) -> [2, 5]
two_missing([], 2)           -> [1, 2]
```

### Constraints
- \(1 \le n \le 300{,}000\) (\(n \ge 2\) in the follow-up). The values in `nums` are distinct integers between 1
  and \(n\); `len(nums)` is \(n - 1\), or \(n - 2\) in the follow-up.
- The largest hidden feeds have 300,000 numbers. Testing each candidate with `k in nums` scans the list every
  time, which is quadratic and will not finish inside the time limit.
- The tests cannot see how much memory you use, but the **Complexity** button can: it profiles `missing` on
  growing inputs and reports peak extra memory. A solution that builds a set shows up there as \(O(n)\) space
  against the reference's \(O(1)\).

### What the interviewer is probing
- Do you reach for a running total (or a running XOR) instead of a data structure, and can you say why it works?
- Can you state the time and space cost of the obvious alternatives: a scan per candidate, a sort, a set?
- For two gaps: can you find a second equation, or a way to split the problem into two one-gap problems?
