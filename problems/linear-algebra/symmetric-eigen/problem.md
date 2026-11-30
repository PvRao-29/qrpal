---
title: Full Spectrum of a Symmetric Matrix
difficulty: Hard
order: 13
minutes: 50
tags: eigenvalues, jacobi rotations, correlation matrix
refs: Kolter & Do, Linear Algebra Review, §3.12 (eigenvalues and eigenvectors), §3.13 (symmetric matrices: real eigenvalues, orthonormal eigenvectors, definiteness); Zhou, ch. 3.6 (Determinant, eigenvalue and eigenvector; Positive semidefinite/definite matrix); Max Dama on Automated Trading, §6.2 (cleaning a sample covariance through its eigenvalues), §6.3 (overriding a correlation by hand)
---
The standard library has no eigen-solver. Write one that returns **every** eigenvalue of a symmetric matrix.

```
eigenvalues(A: list) -> list      # all n eigenvalues, repeated by multiplicity, largest first
```

\(A\) is an \(n \times n\) symmetric matrix (a list of rows), with \(n\) up to 10. The matrices are not friendly:
eigenvalues can be negative, zero, repeated, equal in size with opposite signs, or equal to seven digits.
Power iteration followed by deflation, the method of *First Principal Component*, stalls on exactly these
cases, because its speed depends on the gap between the two eigenvalues of largest absolute value. You need a
method that works on the whole spectrum at once.

One such method uses only things you already know. If \(J\) is orthogonal, \(J^\top A J\) has the same
eigenvalues as \(A\). Let \(J\) be a rotation in the plane of coordinates \(p\) and \(q\), with the angle chosen
so that entry \((p, q)\) of \(J^\top A J\) becomes zero. Do that for every pair \(p < q\) in turn, and repeat the
sweep until the off-diagonal entries are negligible: what remains on the diagonal is the spectrum. (The QR
algorithm with shifts is the other standard choice.)

### Example
```
eigenvalues([[2, 1], [1, 2]])                                -> [3.0, 1.0]
eigenvalues([[0, 1], [1, 0]])                                -> [1.0, -1.0]
eigenvalues([[1, 2, 2], [2, 4, 4], [2, 4, 4]])               -> [9.0, 0.0, 0.0]
eigenvalues([[1, 0.9, -0.9], [0.9, 1, 0.9], [-0.9, 0.9, 1]]) -> [1.9, 1.9, -0.8]
```

The last matrix claims that X and Y are 0.9 correlated, Y and Z are 0.9 correlated, and X and Z are \(-0.9\)
correlated. The negative eigenvalue says that no three random variables behave that way.

### Follow-up: repairing a correlation matrix
A correlation matrix put together one entry at a time (each pair estimated on its own sample, or a few entries
overridden by hand) is symmetric with ones on the diagonal, but can have negative eigenvalues. Then some
portfolio has negative "variance" and every optimiser downstream will find it. A standard repair clips the
spectrum:

```
repair_correlation(C: list, floor: float) -> list
```

1. Decompose \(C = \sum_i \lambda_i\, q_i q_i^\top\) with **orthonormal** eigenvectors \(q_i\).
2. Raise every eigenvalue below `floor` to `floor`: \(\lambda_i^+ = \max(\lambda_i, \texttt{floor})\).
3. Rebuild \(B = \sum_i \lambda_i^+\, q_i q_i^\top\).
4. Rescale rows and columns so that the diagonal is 1 again: \(R_{ij} = B_{ij} / \sqrt{B_{ii} B_{jj}}\). Return
   \(R\) as a list of rows.

Eigenvectors are only defined up to sign, and inside a repeated eigenvalue up to a choice of basis. \(B\) does
not depend on those choices as long as the \(q_i\) are orthonormal, so the answer is unique. Working out *why* is
part of the problem.

```
repair_correlation([[1, 0.9, -0.9], [0.9, 1, 0.9], [-0.9, 0.9, 1]], 0)
        -> [[1.0, 0.5, -0.5], [0.5, 1.0, 0.5], [-0.5, 0.5, 1.0]]
repair_correlation([[1, 0.9, 0.3], [0.9, 1, -0.4], [0.3, -0.4, 1]], 0)
        -> [[1.0, 0.809746, 0.260409], [0.809746, 1.0, -0.355671], [0.260409, -0.355671, 1.0]]
repair_correlation([[1, 0.3, 0.2], [0.3, 1, 0.1], [0.2, 0.1, 1]], 0.01)
        -> [[1.0, 0.3, 0.2], [0.3, 1.0, 0.1], [0.2, 0.1, 1.0]]         # nothing below the floor: unchanged
```

### Constraints and conventions
- `eigenvalues`: \(1 \le n \le 10\); \(A\) is exactly symmetric with entries of absolute value at most 20. Each
  eigenvalue is checked, in order, to a relative tolerance of \(10^{-8}\) (absolute \(10^{-9}\) near zero), so
  iterate until the off-diagonal part is at rounding level, not for a fixed handful of sweeps.
- `repair_correlation`: \(2 \le n \le 10\); \(C\) is exactly symmetric with ones on the diagonal and
  off-diagonal entries in \([-1, 1]\); \(0 \le \texttt{floor} \le 0.5\). If no eigenvalue is below `floor`, the
  answer is \(C\) itself. Every entry is checked to the same tolerance.
- The diagonal of \(B\) is never below 1, so step 4 cannot divide by zero.

### What the interviewer is probing
- Can you design an eigen-solver from the two facts you have (orthogonal changes of basis preserve eigenvalues;
  a \(2 \times 2\) symmetric matrix can be diagonalised by a rotation) and make it converge on awkward spectra?
- Do you see that "clip the eigenvalues" is a function of the matrix, not of the particular eigenvectors your
  solver happened to return?
- Do you know why an estimated correlation matrix can be invalid, and what a negative eigenvalue means for a
  portfolio?
