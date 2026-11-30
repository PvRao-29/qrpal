---
title: Counting Without Listing
difficulty: Easy
order: 1
minutes: 10
tags: counting, binomial coefficients, stars and bars
refs: Zhou, ch. 4.2 (Combinatorial Analysis); Bester, Interview Primer, question 23 (nCr without three factorials)
---
Most probability questions start with "how many ways". Write the three counting tools you will reach for most
often. Every answer is an **exact integer**, and some are far too large for a float, so stay in integer
arithmetic throughout.

**Choosing.** The number of ways to pick an unordered set of \(k\) items out of \(n\) distinct items. Return 0
when \(k < 0\) or \(k > n\).

```
choose(n: int, k: int) -> int
```

Build it with a loop of multiplications and exact divisions. Do not call `math.comb` or `math.factorial`: \(n\)
can be as large as \(10^{18}\), where \(n!\) cannot even be written down, but the answer is still small whenever
\(k\) or \(n - k\) is small.

**Arranging.** A word has `counts[i]` copies of its \(i\)-th distinct letter. Return the number of different
orderings of all its letters. Copies of the same letter are indistinguishable.

```
arrangements(counts: list) -> int
```

### Example
```
choose(5, 2)             -> 10
choose(52, 5)            -> 2598960      # five-card hands
choose(10**18, 2)        -> 499999999999999999500000000000000000
arrangements([2, 1])     -> 3            # AAB, ABA, BAA
arrangements([1, 4, 4, 2]) -> 34650      # MISSISSIPPI: one M, four I, four S, two P
```

### Follow-up: sums
In how many ways can `total` be written as an **ordered** sum of exactly `parts` integers? If `positive` is
false the integers may be zero or more; if it is true each must be at least 1. Order matters: \(1 + 2\) and
\(2 + 1\) are different.

```
count_sums(total: int, parts: int, positive: bool) -> int
```

```
count_sums(2, 2, False)  -> 3     # 0+2, 1+1, 2+0
count_sums(10, 3, False) -> 66
count_sums(10, 3, True)  -> 36
count_sums(3, 5, True)   -> 0     # five positive integers sum to at least 5
```

### Constraints
- `choose`: \(0 \le n \le 10^{18}\), any integer \(k\), and \(\min(k, n - k) \le 2000\) whenever \(0 \le k \le n\).
- `arrangements`: up to 30 counts, each \(\ge 0\), summing to at most 2000. A zero count is a letter that does
  not appear. An empty list is the empty word, which has exactly 1 ordering.
- `count_sums`: \(0 \le \text{total} \le 10^{12}\), \(1 \le \text{parts} \le 500\).
- Answers are compared exactly as integers. (Very large ones may be shown rounded in the results panel; the
  comparison is still exact.)

### What the interviewer is probing
- Do you know which counts divide out an overcount (order within the chosen set, copies of the same letter)?
- Can you compute a binomial coefficient without overflow or rounding, and say why each division is exact?
- Do you turn "sums of integers" into a picture (stars and bars) instead of trying to enumerate?
