---
title: Ways to Make Change
difficulty: Medium
order: 9
minutes: 20
tags: generating functions, dynamic programming, partitions
---
You have an unlimited supply of coins of each denomination in `coins` (distinct positive integers). Count the ways
to pay exactly `amount`, modulo the prime `mod`, in two senses:

- **unordered**: a way is a multiset of coins; \(1 + 2\) and \(2 + 1\) are the same way;
- **ordered**: a way is a sequence of coins paid one after another; \(1 + 2\) and \(2 + 1\) are different.

```
ways_unordered(amount: int, coins: list, mod: int) -> int
ways_ordered(amount: int, coins: list, mod: int) -> int
```

Paying 0 can be done in exactly one way (with no coins), in both senses.

### Example
```
ways_unordered(5, [1, 2, 5], 10**9 + 7)              -> 4      # 5; 2+2+1; 2+1+1+1; 1+1+1+1+1
ways_ordered(5, [1, 2, 5], 10**9 + 7)                -> 9
ways_unordered(100, [1, 5, 10, 25, 50], 10**9 + 7)   -> 292
ways_unordered(3, [2], 10**9 + 7)                    -> 0
```

### Follow-up: a limited supply
Now you hold at most `limits[i]` coins of denomination `coins[i]`. Count the unordered ways.

```
ways_limited(amount: int, coins: list, limits: list, mod: int) -> int
```

```
ways_limited(10, [1, 2, 5], [2, 3, 1], 10**9 + 7)   -> 1      # 5 + 2 + 2 + 1
ways_limited(5, [1, 2, 5], [5, 2, 1], 10**9 + 7)    -> 4
```

### Constraints
- \(0 \le\) `amount` \(\le 10^5\); 1 to 50 denominations, each between 1 and \(10^4\); `mod` is a prime above \(10^5\).
- `limits[i]` between 0 and \(10^9\) (a limit of 0 means you hold none of that coin).
- The whole test run has 20 seconds, and some tests have an amount of \(10^5\) with dozens of coins: aim for
  \(O(\text{amount} \times \text{number of coins})\), independent of the limits.

### What the interviewer is probing
- Can you write the count as a coefficient of a product of power series, one factor per denomination, and read the
  DP off that product?
- Do you know which loop order counts multisets and which counts sequences, and why?
- For the follow-up: do you avoid an inner loop over the limit by multiplying by \(1 - x^{(m+1)c}\) and dividing by
  \(1 - x^c\)?
