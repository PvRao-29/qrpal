---
title: Paths That Respect a Barrier
difficulty: Easy
order: 7
minutes: 15
tags: reflection principle, lattice paths, random walk
---
A lattice path from \((0, 0)\) to \((a, b)\) takes \(a\) unit steps right and \(b\) unit steps up, in some order: there are
\(\binom{a+b}{a}\) of them. Equivalently, it is a random walk \(d = y - x\) that moves \(+1\) on an up-step and \(-1\) on a
right-step.

For an integer \(t \ge 1\), count the paths that **never touch** the line \(y = x + t\) (no lattice point of the path,
including the endpoint, lies on it). Return the count modulo the prime `mod`.

```
paths_avoiding(a: int, b: int, t: int, mod: int) -> int
```

### Example
```
paths_avoiding(2, 2, 1, 10**9 + 7)   -> 2        # RRUU and RURU stay on or below the diagonal
paths_avoiding(3, 1, 1, 10**9 + 7)   -> 3        # RRRU, RRUR, RURR
paths_avoiding(3, 4, 2, 10**9 + 7)   -> 14
paths_avoiding(2, 3, 1, 10**9 + 7)   -> 0        # the endpoint is on the line
```

### Follow-up: a band
Now there are two barriers, \(y = x + t\) and \(y = x - s\) with \(s, t \ge 1\). Count the paths that touch neither: the walk
\(d\) must stay strictly between \(-s\) and \(t\) the whole time.

```
paths_in_band(a: int, b: int, s: int, t: int, mod: int) -> int
```

```
paths_in_band(3, 3, 2, 2, 10**9 + 7)   -> 8      # d stays in {-1, 0, 1}: each pair of steps leaves 0 and comes back
paths_in_band(2, 2, 2, 1, 10**9 + 7)   -> 1      # only RURU
paths_in_band(4, 4, 10, 1, 10**9 + 7)  -> 14     # the lower barrier is never reached
```

### Constraints
- \(0 \le a, b \le 10^6\), \(1 \le s, t \le 2 \cdot 10^6\); `mod` is a prime larger than \(a + b\). Return a value in
  \(0, \dots,\) `mod` \(- 1\).
- The start \((0, 0)\) is strictly between the barriers, since \(s, t \ge 1\). The empty path (\(a = b = 0\)) counts once.
- A grid table costs \(a \times b\) steps: far too many at \(10^6 \times 10^6\). Find a formula that costs \(O(a + b)\).

### What the interviewer is probing
- Do you see the one-to-one map between bad paths and unrestricted paths from a reflected start point, and can you
  say exactly where it reflects (the first touch, the line itself, not the line below it)?
- With two barriers, do you know why a single subtraction overcorrects, and how alternating reflections fix it?
- Do you work modulo a prime with precomputed factorials and inverse factorials rather than giant integers?
