---
title: Tridiagonal Solves
difficulty: Hard
order: 19
minutes: 45
tags: tridiagonal, linear systems, pivoting, sherman-morrison
---
Tridiagonal systems are everywhere in quantitative work: the implicit step of every finite-difference PDE pricer
(Crank–Nicolson for Black–Scholes), cubic splines, the AR(1) precision matrix, Kalman smoothers. A dense solve
costs \(O(n^3)\); a tridiagonal one should cost \(O(n)\). The interesting questions are when you may skip
pivoting, how to pivot without losing \(O(n)\), and what to do when the system wraps around.

The system has \(n\) unknowns. Row \(i\) reads

$$\text{sub}[i-1]\,x_{i-1} + \text{diag}[i]\,x_i + \text{sup}[i]\,x_{i+1} = \text{rhs}[i],$$

with `sub` and `sup` of length \(n - 1\) (`sub[i]` is the entry below the diagonal in row \(i + 1\), `sup[i]` the one
above it in row \(i\)).

### Part 1: the Thomas algorithm
Gaussian elimination **without** pivoting, specialised to three bands, in \(O(n)\). Return \(x\), or `None` if a
pivot is exactly 0. It is stable when the matrix is diagonally dominant by rows or symmetric positive definite.

```
thomas(sub: list, diag: list, sup: list, rhs: list) -> list
```

### Part 2: pivoting in O(n)
Return \(x\) for **any** nonsingular tridiagonal matrix, still in \(O(n)\), using partial pivoting; `None` if the
matrix is singular (a pivot is exactly 0 even after pivoting). Thomas on such a matrix can be wrong in every digit.

```
tridiag_pivoted(sub: list, diag: list, sup: list, rhs: list) -> list
```

### Example
```
thomas([1.0], [2.0, 2.0], [1.0], [3.0, 3.0])                          -> [1.0, 1.0]
thomas([1.0], [0.0, 1.0], [1.0], [1.0, 2.0])                          -> None
tridiag_pivoted([1.0], [0.0, 1.0], [1.0], [1.0, 2.0])                 -> [1.0, 1.0]
tridiag_pivoted([1.0, 1.0], [1e-20, 1.0, 1.0], [1.0, 2.0], [1.0, 2.0, 3.0])  -> [-3.0, 1.0, 2.0]
thomas([1.0, 1.0], [1e-20, 1.0, 1.0], [1.0, 2.0], [1.0, 2.0, 3.0])    -> [0.0, 1.0, 2.0]       # x_0 is lost
tridiag_pivoted([2.0], [1.0, 4.0], [2.0], [1.0, 2.0])                 -> None
```

### Follow-up: periodic systems
With periodic boundary conditions (a spline on a closed curve, a PDE on a circle, a seasonal smoother) the first
and last unknowns are coupled too. Now `sub` and `sup` have length \(n\), and row \(i\) reads

$$\text{sub}[i]\,x_{(i-1) \bmod n} + \text{diag}[i]\,x_i + \text{sup}[i]\,x_{(i+1) \bmod n} = \text{rhs}[i],$$

so `sub[0]` is the top-right corner and `sup[n-1]` the bottom-left one. Solve it in \(O(n)\) (the matrices in
the tests are diagonally dominant).

```
cyclic_tridiag(sub: list, diag: list, sup: list, rhs: list) -> list
```

```
cyclic_tridiag([1.0] * 3, [4.0] * 3, [1.0] * 3, [6.0] * 3)    -> [1.0, 1.0, 1.0]
```

### Constraints
- \(1 \le n \le 2000\) (\(n \ge 3\) for the cyclic system). The hidden tests include \(n = 2000\), too large for a
  dense solve, and barely dominant matrices for Thomas.
- Every component is checked to a relative \(10^{-9}\) (absolute \(10^{-10}\)).
- Thomas's `None` is for an exactly zero pivot only; the tests that expect it have one.

### What the interviewer is probing
- Can you derive the Thomas recurrences, and say exactly why diagonal dominance makes pivoting unnecessary?
- Can you pivot in a banded matrix and say what fill-in a row swap creates?
- For the cyclic system: can you write the corners as a rank-one correction and apply Sherman–Morrison with two
  ordinary tridiagonal solves?
