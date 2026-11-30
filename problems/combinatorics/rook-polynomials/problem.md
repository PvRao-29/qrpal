---
title: Forbidden Positions
difficulty: Medium
order: 20
minutes: 25
tags: rook polynomials, inclusion-exclusion, derangements
---
Assign \(n\) traders to \(n\) desks, one each: a permutation \(\sigma\), where trader \(i\) gets desk \(\sigma(i)\). Some pairs
(trader \(i\), desk \(j\)) are forbidden. Derangements forbid \(\sigma(i) = i\); here the forbidden set is arbitrary. Draw it as a
**board**: the forbidden cells \((i, j)\) of an \(n \times n\) grid.

A placement of \(k\) **non-attacking rooks** on the board is a choice of \(k\) forbidden cells, no two in the same row or
column. Let \(r_k\) be the number of such placements (\(r_0 = 1\)).

```
rook_numbers(cells: list) -> list                    # [r_0, r_1, ..., r_m], m the most rooks that fit
avoiding_permutations(n: int, cells: list) -> int    # permutations of 0..n-1 using no forbidden cell
```

Cells are `[row, col]` pairs, 0-indexed; duplicates count once.

### Example
```
rook_numbers([[0, 0], [1, 1], [2, 2]])              -> [1, 3, 3, 1]
avoiding_permutations(3, [[0, 0], [1, 1], [2, 2]])  -> 2         # the derangements of three
rook_numbers([[0, 0], [0, 1], [1, 0], [1, 1]])      -> [1, 4, 2]
avoiding_permutations(4, [])                         -> 24
```

### Follow-up: the ménage problem
\(n\) couples sit around a table, alternating sexes; the women are already seated, and each man may sit in neither seat
next to his partner. That is: count the permutations \(\sigma\) of \(\{0, \dots, n-1\}\) with \(\sigma(i) \ne i\) and \(\sigma(i) \ne (i + 1) \bmod n\) for
every \(i\).

```
menage(n: int) -> int
```

```
menage(3)  -> 1
menage(4)  -> 2
menage(6)  -> 80
```

### Constraints
- `rook_numbers`: up to 64 cells, coordinates \(0..199\), with at most 16 distinct columns.
- `avoiding_permutations`: \(1 \le n \le 200\), forbidden cells inside the \(n \times n\) grid, at most 16 distinct columns.
  Counting permutations directly is hopeless at \(n = 200\); the board is small, the answer is not.
- `menage`: \(1 \le n \le 1000\) (for \(n = 1\) and \(n = 2\) every seat is forbidden: 0).
- Exact integers.

### What the interviewer is probing
- Can you set up inclusion-exclusion over the forbidden cells, and see that only sets of non-attacking cells
  contribute, each with \((n - k)!\) completions?
- Can you compute rook numbers of a small board by a DP over rows with the used columns as state?
- For the ménage board: can you count \(k\) non-attacking rooks on it by recognising its shape (a cycle) and counting
  non-adjacent selections?
