---
title: Tiling a Strip
difficulty: Easy
order: 4
minutes: 15
tags: tilings, linear recurrences, matrix powers
---
Count the ways to tile a board completely, with no overlaps and nothing sticking out, and report the count modulo
`mod`. Pieces may be rotated; two tilings are different if some cell is covered by a different piece placement.

**Dominoes on a 3 x n board.** A domino covers two cells that share an edge.

```
tilings_3xn(n: int, mod: int) -> int
```

**Dominoes and L-trominoes on a 2 x n board.** An L-tromino is a 2 x 2 square with one cell removed, in any of its
four orientations.

```
tilings_2xn_tromino(n: int, mod: int) -> int
```

### Example
```
tilings_3xn(2, 1000)              -> 3
tilings_3xn(8, 1000)              -> 153
tilings_3xn(7, 1000)              -> 0       # 21 cells
tilings_2xn_tromino(3, 1000)      -> 5
tilings_2xn_tromino(5, 1000)      -> 24
```

The five tilings of the 2 x 3 board: three vertical dominoes; a vertical domino with two horizontal dominoes on
either side of it (two ways); and two L-trominoes interlocking (two ways).

### Follow-up: a 4 x n board
Dominoes only, on a 4 x n board.

```
tilings_4xn(n: int, mod: int) -> int
```

```
tilings_4xn(2, 1000) -> 5
tilings_4xn(4, 1000) -> 36
```

### Constraints
- \(0 \le n \le 10^{18}\); the empty board (\(n = 0\)) has exactly one tiling.
- \(2 \le\) `mod` \(\le 2^{61}\). Return a value in \(0, \dots,\) `mod` \(- 1\).
- A loop over \(n\) cannot finish: find a recurrence of fixed order and raise its matrix to the \(n\)-th power.

### What the interviewer is probing
- Do you classify tilings by how they end (the shape of the last column or two) and turn that into a recurrence,
  introducing an auxiliary count for a jagged edge when you need one?
- Can you go from a recurrence to an \(O(\log n)\) algorithm, and handle negative coefficients modulo `mod`?
- For the follow-up: do you see the general method (states are column profiles, the count is an entry of a
  matrix power) rather than hunting for a pattern in the first few numbers?
