---
title: Distinct Parts and Odd Parts
difficulty: Medium
order: 10
minutes: 25
tags: partitions, generating functions
---
A **partition** of \(n\) writes it as a sum of positive integers where order does not matter: \(4 = 3 + 1 = 1 + 3\) is one
partition. The five partitions of 4 are 4, 3+1, 2+2, 2+1+1 and 1+1+1+1.

Return the number of partitions of \(n\); the number whose parts are all **different**; and the number whose parts
are all **odd**.

```
partitions(n: int) -> int
distinct_parts(n: int) -> int
odd_parts(n: int) -> int
```

### Example
```
partitions(4)       -> 5
partitions(100)     -> 190569292
distinct_parts(6)   -> 4       # 6, 5+1, 4+2, 3+2+1
odd_parts(6)        -> 4       # 5+1, 3+3, 3+1+1+1, 1+1+1+1+1+1
distinct_parts(0)   -> 1       # the empty partition
```

The last two agree, and not by accident. Find out why: it is what makes the large cases fast.

### Follow-up: exactly k distinct parts
Return the number of partitions of \(n\) into exactly \(k\) distinct parts.

```
distinct_parts_k(n: int, k: int) -> int
```

```
distinct_parts_k(10, 3)  -> 4      # 7+2+1, 6+3+1, 5+4+1, 5+3+2
distinct_parts_k(6, 3)   -> 1      # 3+2+1
distinct_parts_k(5, 4)   -> 0      # four distinct parts sum to at least 10
```

### Constraints
- \(0 \le n \le 10^4\), \(0 \le k \le 200\). Exact integers (\(p(10^4)\) has 107 digits).
- \(n = 0\) has exactly one partition, the empty one, which has distinct parts, odd parts and 0 parts.
- The whole test run has 20 seconds. An \(O(n^2)\) table of big integers at \(n = 10^4\) (about \(5 \cdot 10^7\) additions) does
  not fit; aim for \(O(n^{1.5})\).

### What the interviewer is probing
- Can you write each count as the coefficient of a product, and manipulate the products (multiply and divide by the
  same factors) to prove that two counts are equal?
- Do you know a recurrence for \(p(n)\) that uses only \(O(\sqrt n)\) earlier values (the pentagonal numbers), or can
  you derive a fast one for distinct parts from the structure of the parts?
- For the follow-up: do you see the staircase that turns "distinct" into "at most \(k\) parts"?
