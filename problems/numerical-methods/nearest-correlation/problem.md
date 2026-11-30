---
title: The Nearest Correlation Matrix
difficulty: Hard
order: 20
minutes: 50
tags: correlation matrix, positive semidefinite, alternating projections, eigenvalues
refs: Higham, Computing the nearest correlation matrix: a problem from finance, IMA Journal of Numerical Analysis 22(3), 329-343 (2002)
---
A correlation matrix estimated pairwise (each pair over the dates both assets traded), stitched together from
different sources, or edited by hand for a stress scenario ("set these correlations to 0.9") is usually **not**
positive semidefinite. Feed it to a Cholesky factorisation for simulation, or to a portfolio optimiser, and it
fails or produces nonsense: some portfolio appears to have negative variance. The standard repair is the
**nearest** correlation matrix: the symmetric positive semidefinite matrix with unit diagonal that is closest to
the given one in the Frobenius norm \(\lVert X - A\rVert_F = \big(\sum_{ij} (X_{ij} - A_{ij})^2\big)^{1/2}\).

### Part 1: the nearest PSD matrix
For a symmetric \(A\), return the nearest symmetric positive semidefinite matrix in the Frobenius norm. (It does
not keep the unit diagonal.)

```
psd_projection(A: list) -> list
```

### Part 2: the nearest correlation matrix
Return the nearest correlation matrix to a symmetric \(A\) (given with a unit diagonal). There is no closed form:
use alternating projections between the PSD matrices and the unit-diagonal matrices, **with Dykstra's
correction** (plain alternating projections converge to a correlation matrix, but not to the nearest one).
Iterate until successive iterates agree to about \(10^{-12}\); the answer must have an exact unit diagonal.

```
nearest_correlation(A: list) -> list
```

### Example
```
psd_projection([[1.0, 0.0], [0.0, -1.0]])        -> [[1.0, 0.0], [0.0, 0.0]]
psd_projection([[1.0, 2.0], [2.0, 1.0]])         -> [[1.5, 1.5], [1.5, 1.5]]
nearest_correlation([[1.0, 1.5], [1.5, 1.0]])    -> [[1.0, 1.0], [1.0, 1.0]]
nearest_correlation([[1.0, 1.0, 0.0], [1.0, 1.0, 1.0], [0.0, 1.0, 1.0]])
    -> [[1.0, 0.76069, 0.15730], [0.76069, 1.0, 0.76069], [0.15730, 0.76069, 1.0]]
```

For the last example, clipping the negative eigenvalue and rescaling to a unit diagonal gives a valid correlation
matrix that is off by 0.06; alternating projections without Dykstra's correction are off by 0.007.

### Constraints
- \(2 \le n \le 6\), \(A\) symmetric with entries of absolute value at most 3 (unit diagonal in Part 2).
- Part 1 is checked to \(10^{-9}\); Part 2 entry by entry to an absolute \(10^{-7}\).
- No numpy: you need a symmetric eigendecomposition (Jacobi rotations are the simplest to write).

### What the interviewer is probing
- Why is clipping negative eigenvalues the Frobenius projection onto the PSD cone?
- Why does naive "clip, then rescale" not give the nearest correlation matrix, and why do plain alternating
  projections converge to the wrong point while Dykstra's do not?
- What does the answer look like (some eigenvalues exactly zero, i.e. it lies on the boundary of the cone), and
  what does that mean for simulating from it?
