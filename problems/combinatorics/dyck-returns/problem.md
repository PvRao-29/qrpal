---
title: Mountain Ranges
difficulty: Easy
order: 2
minutes: 15
tags: catalan numbers, lattice paths, bijections
---
A **mountain range** of size \(n\) is a sequence of \(n\) up-steps U and \(n\) down-steps D that never dips below the
starting level: every prefix has at least as many U's as D's. They also go by the name Dyck paths, and the same
count turns up for balanced bracket strings, ways to triangulate a polygon, and binary trees.

```
mountains(n: int) -> int          # number of mountain ranges of size n (exact integer)
```

A **return** is a moment, after the start, at which the path is back at ground level (the end of the path is
always one). A range of size \(n\) has between 1 and \(n\) returns.

```
mountains_with_returns(n: int, k: int) -> int     # mountain ranges of size n with exactly k returns
```

### Example
The five ranges of size 3 are UUUDDD, UUDUDD, UUDDUD, UDUUDD and UDUDUD. Their returns are 1, 1, 2, 2 and 3.

```
mountains(3)                    -> 5
mountains(10)                   -> 16796
mountains_with_returns(3, 1)    -> 2
mountains_with_returns(3, 2)    -> 2
mountains_with_returns(4, 2)    -> 5
```

### Follow-up: peaks
A **peak** is a U immediately followed by a D. Return the number of ranges of size \(n\) with exactly \(k\) peaks.

```
mountains_with_peaks(n: int, k: int) -> int
```

```
mountains_with_peaks(3, 2) -> 3      # UUDUDD, UUDDUD, UDUUDD
mountains_with_peaks(4, 2) -> 6
```

### Constraints
- \(0 \le n \le 3000\). The empty path (\(n = 0\)) is one mountain range, with 0 returns and 0 peaks.
- Any integer \(k\) may be asked: return 0 when no range of size \(n\) has exactly \(k\) returns (or peaks).
- Answers are exact integers with up to about 1,800 digits. A table over (position, height, count) is far too slow
  at \(n = 3000\): find the closed forms.

### What the interviewer is probing
- Can you count paths that must stay above a line by counting the bad ones (a reflection) instead of recursing?
- Can you decompose a range at its returns, and turn a statement about \(k\) pieces into one path-counting question?
- Do you know the Catalan family well enough to move between its members (paths, brackets, trees) when one of
  them makes a question easy?
