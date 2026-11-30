---
title: The k Largest
difficulty: Medium
order: 5
minutes: 20
tags: heaps, streams
refs: MIT Quant Bible, §7.5 (the k largest elements of an array: sort, sorted buffer, or heap)
---
At the end of the day you want the `k` largest trades on the tape by notional, largest first. The tape has
millions of prints; `k` is ten.

```
top_k(values: list, k: int) -> list
```

Return the `k` largest values in **descending** order. Equal values are separate trades and each counts. If
there are fewer than `k` values return all of them, sorted descending; `k = 0` returns `[]`. Aim for
\(O(n \log k)\) time and \(O(k)\) extra space.

### Example
```
top_k([5.0, 1.0, 9.0, 3.0, 9.0, 7.0], 3) -> [9.0, 9.0, 7.0]
top_k([2.0, 8.0, 5.0], 10)               -> [8.0, 5.0, 2.0]
```

### Follow-up: a live stream
Now the trades arrive one at a time and the tape never ends, so you cannot store it. Keep the current top `k`
using \(O(k)\) memory.

```
class TopK:
    def __init__(self, k: int)
    def add(self, x: float) -> None        # one more trade
    def current(self) -> list              # the k largest so far, descending (fewer if fewer were added)
```

```
s = TopK(2)
s.add(4.0); s.add(1.0)
s.current()   -> [4.0, 1.0]
s.add(6.0)
s.current()   -> [6.0, 4.0]
s.add(5.0)
s.current()   -> [6.0, 5.0]
```

`add` should cost \(O(\log k)\) and `current` \(O(k \log k)\).

### Constraints
- \(0 \le k\); up to 200,000 values per test; values are floats (checked to a relative tolerance of \(10^{-9}\)).
- One hidden test asks for half of a 200,000-trade tape: removing the maximum `k` times is quadratic there.
- One hidden stream calls `current()` after each of 50,000 `add`s: storing every trade and re-sorting on each
  query is far too slow.

### What the interviewer is probing
- Do you know that the top `k` can be kept in a **min**-heap, and why it is the smallest of the best that you need
  quick access to?
- Can you compare honestly with "just sort it": time, memory, and what changes when the data is a stream?
- Do you handle `k = 0`, `k` larger than the data, and repeated values?
