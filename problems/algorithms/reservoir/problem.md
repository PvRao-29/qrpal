---
title: Reservoir Sampling
difficulty: Medium
order: 8
minutes: 25
tags: sampling, streams
refs: MIT Quant Bible, §7.3 (the camera that holds one picture and a row of houses of unknown length)
---
You want `k` trades drawn uniformly at random from today's tape, to check by hand. The tape is a stream: you see
each trade once, you cannot store them all, and you do not know how many there will be until the close.

The classic answer keeps `k` slots and makes one random decision per trade. To make it testable, the random
numbers are supplied: `uniforms[i]` is a number in \([0, 1)\) to be used for item \(i\) (0-based).

- If \(i < k\), item \(i\) goes into slot \(i\).
- Otherwise compute `j = int(uniforms[i] * (i + 1))`, the product rounded down, in ordinary floating point.
  If \(j < k\), item \(i\) **replaces** whatever is in slot \(j\); if \(j \ge k\) the item is discarded.

```
reservoir(stream: list, k: int, uniforms: list) -> list
```

Return the slots after the whole stream has been processed: a list of `k` items in slot order, or the whole stream
if it has fewer than `k` items. Use \(O(k)\) extra memory.

### Example
```
reservoir(["a", "b", "c", "d", "e", "f"], 2, [0.9, 0.1, 0.5, 0.3, 0.7, 0.05]) -> ["f", "d"]

# a, b fill slots 0 and 1          (their uniforms are not used)
# c: int(0.5 * 3) = 1   -> slot 1 becomes c
# d: int(0.3 * 4) = 1   -> slot 1 becomes d
# e: int(0.7 * 5) = 3   -> not a slot, e is discarded
# f: int(0.05 * 6) = 0  -> slot 0 becomes f
```

### Follow-up 1: is it fair?
Suppose the uniforms really are independent Uniform\([0,1)\) draws. For a stream of \(n\) items, return the
probability that item \(i\) (0-based, \(0 \le i < n\)) is in one of the slots at the end.

```
inclusion_probability(n: int, k: int, i: int) -> float
```

Derive it separately for an early item (\(i < k\)) and a late one, then compare.

### Follow-up 2: how often does it write?
Return the expected number of **replacements** over a stream of \(n\) items: the number of items with \(i \ge k\)
that land in a slot. (The first \(k\) items filling the slots do not count.)

```
expected_replacements(n: int, k: int) -> float
```

```
expected_replacements(4, 1) -> 1.0833333333     # 13/12
```

### Constraints
- \(k \ge 1\); `len(uniforms) == len(stream)`; stream items are integers or strings.
- \(n \le 10^6\) in the follow-ups. Float answers are checked to a relative tolerance of \(10^{-9}\), so
  `expected_replacements` needs the exact sum, not a logarithmic approximation.

### What the interviewer is probing
- Can you prove uniformity, by induction or by a telescoping product, rather than assert it?
- Do you see why the acceptance probability must shrink like \(k/(i+1)\), and what goes wrong with a constant one?
- Can you say how much work the algorithm really does: how many of the \(n\) items ever touch memory?
