---
title: Solve a Linear System
difficulty: Easy
order: 3
minutes: 15
tags: linear systems, elimination, pivoting
refs: Kolter & Do, Linear Algebra Review, §1 (the opening 2x2 system), §3.7 (the inverse); Zhou, ch. 3.6 (LU decomposition and Cholesky decomposition)
---
\(A\) is an \(n \times n\) matrix (a list of rows) and \(b\) is a list of \(n\) numbers. Find the vector \(x\) with
\(Ax = b\), by elimination: subtract multiples of one equation from the others until the system is triangular,
then solve from the bottom up.

```
solve(A: list, b: list) -> list      # the unique solution, or None if A is singular
```

### Example
```
solve([[4, -5], [-2, 3]], [-13, 9])   -> [3.0, 5.0]     # 4*3 - 5*5 = -13 and -2*3 + 3*5 = 9
solve([[0, 1], [1, 0]], [2, 3])       -> [3.0, 2.0]     # the first equation cannot be the first pivot
solve([[1, 2], [2, 4]], [3, 7])       -> None           # no solution
solve([[1, 2], [2, 4]], [3, 6])       -> None           # infinitely many solutions: still not unique
```

### Follow-up: many right-hand sides, and the inverse
```
inverse(A: list) -> list              # the n x n inverse as a list of rows, or None if A is singular
solve_many(A: list, B: list) -> list  # the n x k matrix X with A X = B, or None if A is singular
```

`B` is an \(n \times k\) list of rows: each of its \(k\) **columns** is a right-hand side, and the matching column
of the answer is the solution for it.

```
inverse([[4, 7], [2, 6]])                                -> [[0.6, -0.7], [-0.2, 0.4]]
solve_many([[4, -5], [-2, 3]], [[-13, 1, 0], [9, 0, 1]]) -> [[3.0, 1.5, 2.5], [5.0, 1.0, 2.0]]
```

In the last call the first column of the answer is \((3, 5)\) again, and the other two columns are the inverse
of \(A\). Eliminate **once** and reuse the work for every column, rather than calling `solve` \(k\) times.

### Constraints and conventions
- \(1 \le n \le 8\) and \(1 \le k \le 8\). Entries are integers or short decimals with absolute value at most 20.
- **Pivoting and numerical zero.** In each column use the entry of largest absolute value, on or below the
  diagonal, as the pivot (swap rows to bring it up). If that entry is below \(10^{-9}\) in absolute value, \(A\)
  is singular: return `None`, whatever the right-hand side. The tests are clear-cut: singular matrices are
  exactly singular (the failing pivot comes out as 0 or around \(10^{-16}\)), and in every other matrix each pivot
  is at least 0.1 in absolute value.
- Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero).

### What the interviewer is probing
- Can you carry out elimination and back substitution without a library, and say what each row operation does
  to the solution set (nothing)?
- Do you know why you pivot: a zero pivot breaks the algorithm, and a tiny one wrecks the accuracy?
- Do you see that an inverse is just \(n\) solves sharing one elimination, and that for a single right-hand side
  you never need it?
