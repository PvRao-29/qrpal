---
title: Running Median
difficulty: Medium
order: 6
minutes: 20
tags: heaps, streams
refs: Max Dama on Automated Trading, §3.6 (Math and Logic: "write a function to find the median of a list") and §4.8 (Toolbox: fast online algorithms)
---
The median is the robust centre of a noisy stream: one fat-finger print of a million lots drags a mean far away
and barely moves a median. You want the median of **everything seen so far**, available after every new value,
without re-sorting the history each time.

```
class MedianStream:
    def __init__(self)
    def add(self, x: float) -> None       # one more observation
    def median(self) -> float             # median of all observations so far; None if there are none
```

With an odd number of observations the median is the middle one; with an even number it is the mean of the two
middle ones. Always return a float (or `None`).

`add` must cost \(O(\log n)\) and `median` \(O(1)\).

### Example
```
s = MedianStream()
s.median()             -> None
s.add(5.0); s.median() -> 5.0
s.add(1.0); s.median() -> 3.0      # (1 + 5) / 2
s.add(9.0); s.median() -> 5.0      # 1, 5, 9
s.add(2.0); s.median() -> 3.5      # 1, 2, 5, 9  ->  (2 + 5) / 2
```

### Constraints
- Up to 60,000 `add` calls in one test, often with a `median` call after every one of them. Values repeat.
- Answers are checked to a relative tolerance of \(10^{-9}\).
- Sorting the whole history inside `median()` is \(O(n \log n)\) per query and will not finish on the largest
  hidden stream.

### What the interviewer is probing
- Do you see that the median only needs the *boundary* between the lower and upper halves, not a full sort?
- Can you keep two heaps balanced, and say what the invariants are?
- Do you know the cost of the simpler alternatives (a sorted list with `bisect.insort`, sorting on demand) and
  when they are good enough?
