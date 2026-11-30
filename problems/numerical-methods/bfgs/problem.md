---
title: BFGS with a Line Search
difficulty: Medium
order: 18
minutes: 35
tags: optimisation, quasi-newton, line search
---
Newton's method converges fast but needs the Hessian, and solving with it costs \(O(n^3)\) per step. Gradient
descent needs only the gradient but crawls when the problem is badly conditioned. **BFGS** sits between them: it
builds an approximation \(H\) of the **inverse** Hessian from the gradients it has already seen, one rank-two
update per step, and converges superlinearly. It (or its limited-memory version, L-BFGS) is the default
optimiser for smooth problems: maximum likelihood, logistic regression, calibrating a model to prices.

### Part 1: the update
After a step \(s = x_{k+1} - x_k\) with gradient change \(y = \nabla f(x_{k+1}) - \nabla f(x_k)\), the new
approximation must satisfy the **secant condition** \(H_{k+1} y = s\). The BFGS choice is

$$H_{k+1} = (I - \rho\,s y^\top)\,H_k\,(I - \rho\,y s^\top) + \rho\,s s^\top, \qquad \rho = \frac{1}{y^\top s}.$$

Return it, or `None` if \(y^\top s \le 0\) (the update would lose positive definiteness).

```
bfgs_update(H: list, s: list, y: list) -> list
```

### Part 2: the minimiser
Minimise one of these objectives from `x0` with BFGS: search direction \(p = -H\nabla f\), a backtracking line
search (start at step 1, halve until \(f(x + tp) \le f(x) + 10^{-4}\,t\,\nabla f^\top p\)), the update above
(skipped when \(y^\top s \le 0\)). Return the minimiser.

| `problem["kind"]` | other keys | \(f\) |
|---|---|---|
| `"quadratic"` | `A` (symmetric positive definite), `b` | \(\tfrac12 x^\top A x - b^\top x\) |
| `"rosenbrock"` | `a`, `b` | \((a - x_1)^2 + b\,(x_2 - x_1^2)^2\) |
| `"logistic"` | `X` (rows), `y` (0 or 1), `lam` | \(\sum_i \big[\ln(1 + e^{z_i}) - y_i z_i\big] + \tfrac{\lambda}{2}\lVert w\rVert^2\), \(z = Xw\) |

```
bfgs_minimise(problem: dict, x0: list) -> list
```

Only the minimiser is graded, not the path, so the details of your line search are up to you.

### Example
```
bfgs_update([[1.0, 0.0], [0.0, 1.0]], [1.0, 0.0], [2.0, 0.0])    -> [[0.5, 0.0], [0.0, 1.0]]
bfgs_update([[1.0, 0.0], [0.0, 1.0]], [1.0, 0.0], [-1.0, 0.5])   -> None
bfgs_minimise({"kind": "rosenbrock", "a": 1.0, "b": 100.0}, [-1.2, 1.0])   -> [1.0, 1.0]
bfgs_minimise({"kind": "quadratic", "A": [[4.0, 0.0], [0.0, 0.5]], "b": [2.0, -1.0]}, [0.0, 0.0])   -> [0.5, -2.0]
```

### Constraints
- `bfgs_update`: \(n \le 6\), \(H\) symmetric positive definite; checked to a relative \(10^{-10}\).
- `bfgs_minimise`: \(n \le 20\); the minimiser is unique; checked to \(10^{-6}\) (relative or absolute). The hidden
  tests include a quadratic with condition number \(10^5\), where gradient descent needs millions of steps, and a
  logistic regression on unscaled features whose \(z_i\) reach the thousands at `x0`.
- Gradients are yours to derive (no numerical differentiation needed).

### What the interviewer is probing
- Why the secant condition, and why \(y^\top s > 0\) keeps \(H\) positive definite?
- Why start the line search at \(t = 1\), and what does BFGS converge like near the minimum?
- Can you code \(\ln(1 + e^z)\) and the sigmoid so that they never overflow?
- Near the optimum \(f\) is flat to rounding error: do you know why an Armijo test on \(f\) alone stalls about
  \(\sqrt u\) from the minimiser, and what to test instead?
