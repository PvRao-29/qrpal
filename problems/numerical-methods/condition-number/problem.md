---
title: Condition Numbers
difficulty: Medium
order: 13
minutes: 30
tags: condition number, singular values, numerical stability
---
How many digits of a regression coefficient, a portfolio weight or a hedge ratio can you trust? Solving
\(Ax = b\) is backward stable, but a backward-stable answer can still be wrong in every digit: the **condition
number** \(\kappa_2(A) = \sigma_{\max}/\sigma_{\min}\) (largest over smallest singular value) says how much a
relative error in the data can be amplified in the answer. As a rule of thumb you lose \(\log_{10}\kappa\) of
your 16 digits.

### Part 1: the condition number
Return \(\kappa_2(A)\) for an \(m \times n\) matrix (\(m \ge n\)) of full column rank, to a relative \(10^{-6}\),
for \(\kappa\) up to \(10^{10}\).

```
cond2(A: list) -> float
```

The singular values are the square roots of the eigenvalues of \(A^\top A\). Computing them that way squares the
condition number, and for \(\kappa \approx 10^8\) the small eigenvalue drowns in rounding error. Work on \(A\)
itself.

### Part 2: the amplification you actually get
For a square nonsingular \(A\), let \(Ax = b\) and \(A(x + \delta x) = b + \delta b\). Return

$$\frac{\lVert\delta x\rVert_2 / \lVert x\rVert_2}{\lVert\delta b\rVert_2 / \lVert b\rVert_2},$$

to a relative \(10^{-8}\). It never exceeds \(\kappa_2(A)\), and it equals \(\kappa_2(A)\) for the worst pair
\(b\), \(\delta b\).

```
amplification(A: list, b: list, db: list) -> float
```

### Example
```
cond2([[3.0, 0.0], [0.0, 1.0]])                                      -> 3.0
cond2([[1.0, 0.0], [0.0, 1.0], [0.0, 0.0]])                          -> 1.0
cond2([[1.0, 1.0], [1.0, 1.00000001]])                               -> 400000004.4...
amplification([[1.0, 0.0], [0.0, 1e-6]], [1.0, 0.0], [0.0, 1e-10])   -> 1000000.0
```

### Follow-up: the Hilbert matrix
The \(n \times n\) Hilbert matrix \(H_{ij} = 1/(i + j + 1)\) (\(0 \le i, j < n\)) is the Gram matrix of the
monomials on \([0, 1]\): the normal equations of a polynomial regression. Return the 2-norm condition number of
the **exact** matrix (not of its rounded entries), to a relative \(10^{-9}\), for \(n \le 12\), where \(\kappa\) is
about \(1.7 \times 10^{16}\).

```
hilbert_cond(n: int) -> float
```

```
hilbert_cond(2)    -> 19.28147006790397       # (4 + sqrt 13) / (4 - sqrt 13)
hilbert_cond(3)    -> 524.056777586...
```

### Constraints
- `cond2`: \(1 \le n \le m \le 20\), \(n \le 8\), \(\kappa_2 \le 10^{10}\). `amplification`: \(n \le 6\),
  \(\kappa_2 \le 10^{8}\), and \(\lVert\delta b\rVert / \lVert b\rVert\) as small as \(10^{-14}\).
- `hilbert_cond`: \(1 \le n \le 12\). The `fractions` module is part of the standard library.
- No numpy.

### What the interviewer is probing
- Do you know what \(\kappa\) measures, how it bounds the error, and why \(A^\top A\) is the wrong route to it?
- Can you compute a singular value decomposition (or just the extreme singular values) without a library?
- When the perturbation is tiny, do you compute \(\delta x\) directly instead of subtracting two solutions?
- For the Hilbert matrix, do you see that the smallest eigenvalue is best obtained as the reciprocal of the
  largest eigenvalue of the inverse, and that the inverse can be formed exactly?
