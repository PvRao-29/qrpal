---
title: Gram-Schmidt and QR
difficulty: Medium
order: 9
minutes: 25
tags: orthogonality, qr, projection
refs: Zhou, ch. 3.6 (QR decomposition); Kolter & Do, Linear Algebra Review, §3.8 (orthogonal matrices), §3.9 (projection onto a line)
---
\(A\) is an \(m \times n\) matrix, given as a list of \(m\) rows. If its \(n\) columns are linearly independent,
it can be written in exactly one way as

$$A = QR, \qquad Q^\top Q = I_n, \qquad R \text{ upper triangular with a positive diagonal},$$

where \(Q\) is \(m \times n\) (its columns are orthonormal and span the same space as the columns of \(A\)) and
\(R\) is \(n \times n\). Compute the factorisation.

```
qr(A: list) -> list     # [Q, R], each a list of rows; None if the columns of A are linearly dependent
```

### Example
```
qr([[3], [4]])               -> [[[0.6], [0.8]], [[5.0]]]
qr([[1, 1], [0, 1]])         -> [[[1.0, 0.0], [0.0, 1.0]], [[1.0, 1.0], [0.0, 1.0]]]
qr([[1, 0], [1, 1], [1, 2]]) -> [[[0.57735, -0.707107], [0.57735, 0.0], [0.57735, 0.707107]],
                                 [[1.732051, 1.732051], [0.0, 1.414214]]]
qr([[1, 2], [2, 4], [3, 6]]) -> None      # the second column is twice the first
qr([[1, 2, 3], [4, 5, 6]])   -> None      # three columns in two dimensions
```

In the third example the first column of \(Q\) is \((1, 1, 1)/\sqrt{3}\) and the second is
\((-1, 0, 1)/\sqrt{2}\): the constant, and the centred trend.

### Follow-up: an orthonormal basis from any list of vectors
```
orthonormal_basis(vectors: list) -> list
```
`vectors` is a list of \(k\) vectors of the same length, which may be dependent, repeated or zero. Go through
them **in order**. Keep a vector if it is not a combination of the vectors before it, and for each kept vector
\(v\) output one unit vector \(q\): the part of \(v\) that is perpendicular to everything before it, scaled to
length 1 (with a positive scale factor, so \(q \cdot v > 0\)). Skip the others. Return the list of the \(q\)'s.

```
orthonormal_basis([[3, 4], [1, 0]])                   -> [[0.6, 0.8], [0.8, -0.6]]
orthonormal_basis([[1, 0], [3, 4]])                   -> [[1.0, 0.0], [0.0, 1.0]]         # the order matters
orthonormal_basis([[1, 1, 0], [2, 2, 0], [0, 0, 5]])  -> [[0.707107, 0.707107, 0.0], [0.0, 0.0, 1.0]]
orthonormal_basis([[0, 0, 0], [0, 0, 0]])             -> []
```

### Constraints and conventions
- \(1 \le m, n \le 8\) for `qr`; up to 8 vectors of length up to 8 for `orthonormal_basis`. Entries are integers
  or short decimals with absolute value at most 10.
- **Numerical zero.** A column (or vector) depends on the earlier ones when what is left of it, after removing
  its components along them, has length below \(10^{-9}\). The tests are clear-cut: that length is either at
  least 0.1 or it is zero up to rounding (below \(10^{-12}\)). In `qr`, a single dependent column means `None`.
- With the positive-diagonal convention the answer is unique, so any correct method (Gram-Schmidt, Householder
  reflections, Givens rotations) is accepted, provided you fix the signs at the end.
- Every number is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero).

### What the interviewer is probing
- Can you build an orthonormal basis one vector at a time, using nothing but "subtract the projection"?
- Do you see why the coefficients you subtract are exactly the entries of an upper-triangular \(R\)?
- Do you know what \(QR\) buys you in a regression (a triangular system instead of the normal equations) and
  why the order of the columns matters?
