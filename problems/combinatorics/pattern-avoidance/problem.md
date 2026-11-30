---
title: Permutations Avoiding a Pattern
difficulty: Hard
order: 24
minutes: 50
tags: pattern avoidance, catalan numbers, young tableaux
---
A permutation \(\sigma\) of \(1..n\) **contains** a pattern \(\pi\) of length \(k\) if some \(k\) entries of \(\sigma\), read left to right, are in
the same relative order as \(\pi\); otherwise it **avoids** \(\pi\). For example 4 1 5 3 2 contains 132 (take 1, 5, 3) but
avoids 123. Patterns are lists like `[1, 3, 2]`.

```
avoiders3(n: int, pattern: list) -> int            # permutations of n avoiding one pattern of length 3
avoid_two3(n: int, p: list, q: list) -> int        # avoiding both of two different patterns of length 3
avoiders_1234(n: int) -> int                       # avoiding 1 2 3 4: no increasing subsequence of length 4
```

### Example
```
avoiders3(4, [1, 3, 2])             -> 14
avoiders3(4, [1, 2, 3])             -> 14
avoid_two3(5, [1, 2, 3], [3, 2, 1]) -> 0       # every 5 numbers contain 3 in increasing or decreasing order
avoid_two3(5, [1, 3, 2], [2, 1, 3]) -> 16
avoiders_1234(5)                    -> 103
avoiders_1234(9)                    -> 94359
```

In trading terms, `avoiders_1234(n) / n!` is the probability that \(n\) exchangeable observations contain no rising
run of 4, not necessarily consecutive: the longest increasing subsequence is the classic statistic of a "trend".

### Constraints
- `avoiders3`: \(0 \le n \le 2000\), `pattern` any permutation of `[1, 2, 3]`.
- `avoid_two3`: \(0 \le n \le 2000\), `p` and `q` different permutations of `[1, 2, 3]`.
- `avoiders_1234`: \(0 \le n \le 300\).
- Exact integers. The empty permutation avoids everything. Enumeration stops at \(n \approx 10\), and a DP over
  partial permutations that tracks "the best increasing subsequences so far" is about \(O(n^4)\): too slow at 300.

### What the interviewer is probing
- Do you use the symmetries (reverse, complement, inverse) to cut 6 patterns down to 2 cases, and can you find the
  decomposition that gives Catalan numbers for 132?
- Do you know (or can you discover from small cases and then prove) the classes for pairs of patterns, including the
  Erdős–Szekeres theorem?
- For 1234: do you know that the longest increasing subsequence is a shape statistic of the Robinson–Schensted
  correspondence, and can you turn that into a sum of squared hook-length counts?
