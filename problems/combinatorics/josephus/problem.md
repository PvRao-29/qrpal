---
title: The Last One Standing
difficulty: Easy
order: 5
minutes: 15
tags: josephus, recursion, powers of two
---
\(n\) people, numbered \(1, 2, \dots, n\) clockwise, stand in a circle. Starting from person 1, count clockwise
\(1, 2, \dots, k\); the person on whom \(k\) falls leaves the circle, and the count starts again at 1 with the next
person still standing. This repeats until one person is left. Return that person's number.

```
survivor(n: int, k: int) -> int
```

### Example
```
survivor(7, 3)    -> 4       # removed in the order 3, 6, 2, 7, 5, 1
survivor(41, 3)   -> 31
survivor(10, 2)   -> 5       # 2, 4, 6, 8, 10, 3, 7, 1, 9 leave
survivor(5, 1)    -> 5       # k = 1 removes people in order
survivor(1, 9)    -> 1
```

### Follow-up: who leaves m-th?
Return the number of the person who is the \(m\)-th to leave (\(m = n\) is the survivor, the last one "removed").

```
kth_eliminated(n: int, k: int, m: int) -> int
```

```
kth_eliminated(7, 3, 1) -> 3
kth_eliminated(7, 3, 4) -> 7
kth_eliminated(7, 3, 7) -> 4
```

### Constraints
- `survivor`: \(1 \le k \le 10^6\). For \(k = 2\), \(1 \le n \le 10^{18}\); for every other \(k\), \(1 \le n \le 10^6\). The count
  may wrap around the circle several times when \(k > n\).
- `kth_eliminated`: \(1 \le m \le n \le 10^6\), \(1 \le k \le 10^6\).
- Simulating the circle with a list costs \(O(n^2)\) for the removals, and at \(n = 10^{18}\) nothing that touches every
  person finishes. Exact integer answers.

### What the interviewer is probing
- Can you find the recursion that shrinks the circle by one and say exactly how the numbering shifts?
- For \(k = 2\): do you see what one full pass around the circle does, and turn it into a statement about the binary
  digits of \(n\)?
- Do you test small cases by hand (and check \(k = 1\), \(k > n\), \(n = 1\)) before trusting the formula?
