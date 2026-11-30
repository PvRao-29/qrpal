---
title: How Many Solutions?
difficulty: Easy
order: 4
minutes: 15
tags: rank, linear systems, elimination
refs: Kolter & Do, Linear Algebra Review, §1 (the 2x2 system), §3.6 (linear independence and rank), §3.9 (range and nullspace)
---
You are handed \(m\) linear equations in \(n\) unknowns, written as \(A x = b\). \(A\) is an \(m \times n\) matrix
given as a list of \(m\) rows, and \(b\) is a list of \(m\) numbers. The system can be square, tall
(\(m > n\)) or wide (\(m < n\)).

Without being asked for the solution itself, decide how many solutions there are.

```
count_solutions(A: list, b: list) -> str      # "none", "one" or "infinite"
```

### Example
```
count_solutions([[4, -5], [-2, 3]], [-13, 9])          -> "one"        # x = (3, 5)
count_solutions([[1, 2], [2, 4]], [3, 6])              -> "infinite"   # the second equation repeats the first
count_solutions([[1, 2], [2, 4]], [3, 7])              -> "none"       # same left sides, clashing right sides
count_solutions([[1, 0], [0, 1], [1, 1]], [2, 3, 5])   -> "one"        # three equations, two unknowns, x = (2, 3)
```

### Follow-up: rank and nullity
The answer above is controlled by two numbers. Return them.

```
rank(A: list) -> int        # the largest number of linearly independent columns of A
nullity(A: list) -> int     # the dimension of the null space { x : A x = 0 }
```

```
rank([[1, 4, 2], [2, 1, -3], [3, 5, -1]])     -> 2    # third column = -2 * (first) + (second)
nullity([[1, 4, 2], [2, 1, -3], [3, 5, -1]])  -> 1
```

### Constraints and conventions
- \(1 \le m, n \le 8\). Entries are integers or short decimals of absolute value at most 20 (right-hand sides
  can be a little larger).
- The zero matrix has rank 0. Its null space is everything, so its nullity is \(n\).
- **Numerical zero.** If you eliminate in floating point, pick the largest available entry of the column as the
  pivot and treat anything with absolute value below \(10^{-9}\) as zero (both when looking for a pivot and
  when checking whether a leftover right-hand side is zero). The test matrices are nowhere near that boundary:
  anything that should be zero comes out around \(10^{-15}\). Exact arithmetic with `fractions.Fraction`
  gives the same answers.
- Answers are compared exactly (a string, or an integer).

### What the interviewer is probing
- Do you reach for rank rather than the determinant? A determinant only exists for square systems and cannot
  tell "none" from "infinite".
- Can you say *why* in column-space language: \(Ax\) is a combination of the columns of \(A\), so a solution
  exists exactly when \(b\) is such a combination?
- Do you know that "more unknowns than equations" rules out a unique solution but does **not** guarantee that
  a solution exists?
