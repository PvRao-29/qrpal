---
title: Momentum and the Square Root of Kappa
difficulty: Hard
order: 12
minutes: 45
tags: gradient descent, momentum, eigenvalues
refs: Kolter & Do, Linear Algebra Review, §3.12-3.13 (eigenvalues and eigenvectors; symmetric matrices) and §4.3 (gradients and Hessians of quadratic functions); Zhou, ch. 3.6 (Determinant, eigenvalue and eigenvector)
---
Plain gradient descent forgets where it has been. **Heavy-ball momentum** keeps a velocity: a decaying sum of past
steps. On the least-squares loss of *Gradient Descent and Its Speed Limit*,

$$f(b) = \frac{1}{2n}\,\lVert y - Xb \rVert^2 ,$$

one step with learning rate `lr` and momentum `beta` is

$$v \leftarrow \beta\, v - \text{lr}\cdot\nabla f(b), \qquad b \leftarrow b + v ,$$

in that order: the gradient is taken at the current \(b\), before it moves. Start from \(b = 0\) and \(v = 0\) and
return \(b\) after exactly `steps` steps.

```
heavy_ball(X: list, y: list, lr: float, beta: float, steps: int) -> list
```

### Example
```
heavy_ball([[1, 2], [3, 4]], [1, 2], 0.1, 0, 1) -> [0.35, 0.5]      # beta = 0 is plain gradient descent

ones = [[1], [1], [1], [1]]      y = [2, 4, 6, 8]       # one coefficient; the minimiser is 5

heavy_ball(ones, y, 1, 0.25, 1) -> [5.0]        # lands on the minimum...
heavy_ball(ones, y, 1, 0.25, 2) -> [6.25]       # ...and sails past it: the velocity is still 5
heavy_ball(ones, y, 1, 0.25, 3) -> [5.3125]
```

### Follow-up: how much does momentum buy?
Now the theory, on any quadratic loss whose Hessian has all its eigenvalues in \([\mu, L]\), with
\(0 < \mu \le L\). Write \(\kappa = L/\mu\) for the condition number.

Along an eigenvector of the Hessian with eigenvalue \(\lambda\), the error \(e_k\) (the component of
\(b_k - b^\ast\) in that direction) evolves on its own, and the next error depends on the last **two**. So for
large \(k\) it shrinks or grows by a constant factor per step, the direction's asymptotic rate
\(\rho(\text{lr}, \beta, \lambda) = \limsup_{k \to \infty} |e_k|^{1/k}\) (for a generic start). The method is only as
fast as its slowest direction, and you do not know where in \([\mu, L]\) the eigenvalues sit, so the quantity to
minimise is the worst case

$$R(\text{lr}, \beta) = \max_{\mu \le \lambda \le L} \rho(\text{lr}, \beta, \lambda), \qquad \text{lr} > 0,\; 0 \le \beta < 1 .$$

Derive the pair \((\text{lr}, \beta)\) that minimises \(R\), and the minimal value. Return all three:

```
optimal_heavy_ball(mu: float, L: float) -> list      # [lr, beta, rate]
```

Then compare with plain gradient descent at **its** best: the step size that minimises its worst-case contraction
factor over \([\mu, L]\), and that factor (see *Gradient Descent and Its Speed Limit*). A method with rate \(r\)
shrinks the error by a factor `eps` in \(\ln(\text{eps}) / \ln(r)\) steps. Return that real number (no rounding) for
each method:

```
gd_vs_momentum_steps(mu: float, L: float, eps: float) -> list      # [steps for gradient descent, steps for heavy ball]
```

```
optimal_heavy_ball(1, 4)   -> [0.444444, 0.111111, 0.333333]
optimal_heavy_ball(1, 100) -> [0.033058, 0.669421, 0.818182]
optimal_heavy_ball(2, 2)   -> [0.5, 0.0, 0.0]            # kappa = 1: one step is exact, no momentum needed

gd_vs_momentum_steps(1, 4, 0.001)  -> [13.522727, 6.287710]
gd_vs_momentum_steps(1, 100, 1e-6) -> [690.752501, 68.846677]
```

### Constraints
- `heavy_ball`: \(1 \le n \le 12\), \(1 \le p \le 4\), \(0 \le\) `steps` \(\le 500\), `lr` \(> 0\), \(0 \le \beta < 1\). Do
  not refuse settings that diverge: return whatever the iteration produces. Checked to a relative tolerance of
  \(10^{-6}\).
- `optimal_heavy_ball`: \(0 < \mu \le L\). `gd_vs_momentum_steps`: \(0 < \mu < L\) (strictly, so both rates are
  positive) and \(0 <\) `eps` \(< 1\). Checked to a relative tolerance of \(10^{-9}\): these are closed forms.

### What the interviewer is probing
- Can you turn a two-term recurrence into a statement about the roots of a quadratic, and read the rate off the
  roots?
- Do you find the regime in which the rate does not depend on \(\lambda\) at all, and see why the optimum sits
  where that regime just covers \([\mu, L]\)?
- Can you say in one sentence why gradient descent needs about \(\kappa\) steps and momentum about
  \(\sqrt{\kappa}\), and what that means when \(\kappa\) is \(10^4\)?
- What decides \(\kappa\) in a regression, and which part of it does standardising the features remove?
