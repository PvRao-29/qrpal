---
title: Projection onto a Column Space
difficulty: Medium
order: 5
minutes: 25
tags: projection, least squares, hat matrix
refs: Kolter & Do, Linear Algebra Review, §3.9 (range, nullspace and the projection formula), §4.4 (least squares); MIT Quant Bible, §4.2 (the hat matrix); Max Dama on Automated Trading, §3.3 (the least squares question)
---
\(A\) is an \(m \times n\) matrix (a list of \(m\) rows) whose \(n\) columns are linearly independent, and \(y\)
is a list of \(m\) numbers. Among all combinations of the columns of \(A\), exactly one is closest to \(y\) in
Euclidean distance: the orthogonal projection of \(y\) onto the column space.

```
project(A: list, y: list) -> list           # that closest point, a list of m numbers
residual_norm(A: list, y: list) -> float    # the Euclidean distance from y to it
```

### Example
```
project([[1], [2], [2]], [3, 0, 3])             -> [1.0, 2.0, 2.0]
residual_norm([[1], [2], [2]], [3, 0, 3])       -> 3.0                 # the length of (2, -2, 1)
project([[1, 0], [1, 1], [1, 2]], [1, 0, 2])    -> [0.5, 1.0, 1.5]     # fitted values of a line through 3 points
```

### Follow-up: leverage
The projection is a linear function of \(y\): there is an \(m \times m\) matrix \(H\), depending only on \(A\),
with `project(A, y)` equal to \(Hy\) for every \(y\). Return its diagonal.

```
leverage(A: list) -> list      # [H_11, H_22, ..., H_mm]
```

```
leverage([[1, -1], [1, 0], [1, 1]])  -> [0.833333, 0.333333, 0.833333]
```

\(H_{ii}\) says how much the \(i\)-th fitted value moves when the \(i\)-th observation moves, which is why
regression people call it the leverage of row \(i\).

### Constraints and conventions
- \(1 \le n \le m \le 8\). Entries are integers or short decimals with absolute value at most 10.
- The columns of \(A\) are always independent, and never close to dependent. (\(m = n\) is allowed.)
- Solve a linear system for the coefficients; do not form a matrix inverse. Compute the residual norm from the
  residual vector itself.
- Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero; a residual norm
  that should be exactly 0 is accepted up to \(10^{-6}\)).

### What the interviewer is probing
- Can you derive the normal equations from one geometric fact (the error is perpendicular to the subspace)
  rather than from memory?
- Do you recognise least-squares regression as this projection, with the fitted values as the projected point?
- For the follow-up: do you know why the leverages lie in \([0, 1]\) and what they add up to?
