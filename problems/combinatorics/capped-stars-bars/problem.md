---
title: Sharing With Limits
difficulty: Easy
order: 3
minutes: 15
tags: stars and bars, inclusion-exclusion, dice
---
Stars and bars counts the ways to write a total as an ordered sum of non-negative parts. Real allocations come
with limits: a desk can take at most so many lots, a digit is at most 9, a die shows at most 6. Count the
solutions **with** the limits.

```
count_capped(total: int, parts: int, cap: int) -> int
```

Return the number of integer vectors \((x_1, \dots, x_r)\), \(r =\) `parts`, with \(x_1 + \dots + x_r =\) `total` and
\(0 \le x_i \le\) `cap` for every \(i\). Order matters: \((2, 1)\) and \((1, 2)\) are different solutions.

Then use it for dice. Roll `dice` fair dice, each with faces \(1, 2, \dots,\) `sides`, and return the probability
that the faces add up to `total` (0.0 if that total is impossible).

```
dice_sum_prob(dice: int, sides: int, total: int) -> float
```

### Example
```
count_capped(5, 3, 2)        -> 3        # 2+2+1, 2+1+2, 1+2+2
count_capped(10, 4, 9)       -> 282      # four-digit strings (leading zeros allowed) with digit sum 10
count_capped(7, 2, 100)      -> 8        # the cap never binds
dice_sum_prob(3, 6, 10)      -> 0.125    # 27 of 216
dice_sum_prob(10, 6, 35)     -> 0.0726928...
```

### Follow-up: a different range for every part
Each part now has its own range: `lows[i]` \(\le x_i \le\) `highs[i]`. Return the number of solutions.

```
count_bounded(total: int, lows: list, highs: list) -> int
```

```
count_bounded(10, [1, 0, 2], [4, 3, 5])  -> 6
count_bounded(3, [2, 2], [5, 5])         -> 0     # the lows alone already exceed the total
```

### Constraints
- `count_capped`: \(0 \le\) `parts` \(\le 300\), \(0 \le\) `cap`, `total` \(\le 10^{12}\). With zero parts the only sum is 0
  (one solution, the empty vector). Exact integer answers.
- `dice_sum_prob`: \(1 \le\) `dice` \(\le 300\), \(2 \le\) `sides` \(\le 1000\), `total` any integer. Relative tolerance
  \(10^{-9}\) and **no** absolute tolerance: tiny probabilities such as \(6^{-300}\) must come out right.
- `count_bounded`: up to 16 parts, \(-10^9 \le\) `lows[i]` \(\le\) `highs[i]` \(\le 10^9\) (a part may be negative),
  \(|\)`total`\(| \le 10^{10}\). An empty list of parts has one solution when `total` is 0.
- A table over the running total cannot reach totals of \(10^{12}\).

### What the interviewer is probing
- Do you reduce a cap to "subtract the solutions that break it" and organise the overlaps by inclusion-exclusion?
- Do you see that the alternating sum must be done in exact integers (the terms are much larger than the
  answer)?
- Can you map a dice question onto the capped count with a shift, and notice when the cap is irrelevant?
