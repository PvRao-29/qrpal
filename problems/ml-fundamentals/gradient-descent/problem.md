---
title: Gradient Descent and Its Speed Limit
difficulty: Medium
order: 3
minutes: 25
tags: gradient descent, convexity, eigenvalues
refs: Kolter & Do, Linear Algebra Review, §4.3 (gradients and Hessians of quadratic functions) and §3.13 (eigenvalues of symmetric matrices); Zhou, ch. 3.6 (Determinant, eigenvalue and eigenvector)
---
"Why does gradient descent work, and how large can the step be?" Answer it on the one loss where everything can
be computed exactly, least squares:

$$L(b) = \frac{1}{2n}\,\lVert y - Xb \rVert^2 ,$$

where \(X\) is a list of \(n\) rows of \(p\) numbers. One step with learning rate `lr` replaces \(b\) by
\(b - \text{lr}\cdot\nabla L(b)\); every coordinate moves at once, using the same gradient.

Derive the gradient and return \(b\) after exactly `steps` steps, starting from \(b = 0\).

```
gd(X: list, y: list, lr: float, steps: int) -> list
```

### Example
```
gd([[1, 2], [3, 4]], [1, 2], 0.1, 1) -> [0.35, 0.5]

ones = [[1], [1], [1], [1]]      y = [2, 4, 6, 8]       # one coefficient: the mean of y, which is 5

gd(ones, y, 0.5, 3) -> [4.375]
gd(ones, y, 2, 5)   -> [10.0]       # bounces between 0 and 10 for ever
gd(ones, y, 3, 3)   -> [45.0]       # diverges
```

### Follow-up: justify the step size
The last two lines say there is a threshold. Find it for a general \(X\), and quantify the speed below it.

```
max_stable_lr(X: list) -> float
contraction_factor(X: list, lr: float) -> float
```

- `max_stable_lr` returns the supremum of the learning rates for which gradient descent on this loss converges
  from **every** starting point, for every \(y\). Return `None` if \(X\) is all zeros (the loss is flat, so there
  is no threshold).
- `contraction_factor` returns the smallest \(\rho\) such that a single step always satisfies
  \(\lVert b_{\text{new}} - b^\ast \rVert \le \rho\, \lVert b_{\text{old}} - b^\ast \rVert\), where \(b^\ast\) is the
  least-squares solution and the norm is Euclidean. So \(\rho < 1\) is a guaranteed geometric rate and \(\rho > 1\)
  means some starts diverge. Tests for this function use \(X\) with full column rank, so \(b^\ast\) is unique.

```
max_stable_lr([[2, 0], [0, 1]])            -> 1.0
max_stable_lr(ones)                        -> 2.0
contraction_factor([[2, 0], [0, 1]], 0.5)  -> 0.75
contraction_factor([[2, 0], [0, 1]], 0.8)  -> 0.6
contraction_factor([[2, 0], [0, 1]], 1.2)  -> 1.4
```

You will need extreme eigenvalues of a small symmetric matrix. Any sound method is accepted: power iteration,
Jacobi rotations, or the quadratic formula when \(p = 2\).

### Constraints
- \(1 \le n \le 12\), \(1 \le p \le 4\), \(0 \le\) `steps` \(\le 500\), `lr` \(> 0\).
- `gd` must not refuse a learning rate above the threshold: return whatever the iteration produces.
- Answers are checked to a relative tolerance of \(10^{-6}\). In the hidden `max_stable_lr` tests the second
  largest eigenvalue is below 0.8 times the largest, so power iteration settles quickly.

### What the interviewer is probing
- Can you derive the gradient with the right scaling, and do you move all coordinates from the same gradient?
- Can you turn "does it converge?" into a statement about a matrix: which matrix, and which of its eigenvalues?
- Do you know which step size is the largest stable one and which is merely the safest, and why they differ by a
  factor of two?
- Can you connect the rate to the condition number, and from there to why features are rescaled and why momentum helps?
