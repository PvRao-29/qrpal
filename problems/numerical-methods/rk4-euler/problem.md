---
title: Euler, Runge–Kutta and Stiffness
difficulty: Medium
order: 12
minutes: 25
tags: ode, runge-kutta, stability
---
Ordinary differential equations turn up as a model's deterministic skeleton (the mean of an Ornstein–Uhlenbeck
process, a logistic adoption curve, the inventory of a market maker under a control) and inside every
discretisation of a stochastic model. Solve them with fixed steps from \(t = 0\) to \(t_1\), with
\(h = t_1 / \text{steps}\) and \(t_k = k h\).

**Euler:** \(y_{k+1} = y_k + h\,f(t_k, y_k)\).

**Classical Runge–Kutta (RK4):**
\(k_1 = f(t_k, y_k)\), \(k_2 = f(t_k + \tfrac h2, y_k + \tfrac h2 k_1)\), \(k_3 = f(t_k + \tfrac h2, y_k +
\tfrac h2 k_2)\), \(k_4 = f(t_k + h, y_k + h k_3)\), and \(y_{k+1} = y_k + \tfrac h6 (k_1 + 2k_2 + 2k_3 + k_4)\).

The system is named, with its parameters:

| `system` | `params` | state | equation |
|---|---|---|---|
| `"decay"` | `[lam]` | `[y]` | \(y' = -\lambda\,(y - \cos t)\) |
| `"logistic"` | `[r, K]` | `[y]` | \(y' = r\,y\,(1 - y/K)\) |
| `"oscillator"` | `[omega]` | `[x, v]` | \(x' = v,\; v' = -\omega^2 x\) |
| `"lotka"` | `[a, b, g, d]` | `[x, y]` | \(x' = a x - b x y,\; y' = d x y - g y\) |

Return the state at \(t_1\) as a list.

```
euler(system: str, params: list, y0: list, t1: float, steps: int) -> list
rk4(system: str, params: list, y0: list, t1: float, steps: int) -> list
```

### Example
```
euler("oscillator", [1.0], [1.0, 0.0], 0.1, 1)       -> [1.0, -0.1]
rk4("oscillator", [1.0], [1.0, 0.0], 0.1, 1)         -> [0.9950041666666667, -0.09983333333333334]
rk4("logistic", [1.0, 1.0], [0.5], 1.0, 1000)        -> [0.7310585786300049]      # 1 / (1 + e^-1)
euler("decay", [50.0], [2.0], 1.0, 20)               -> [3325.48126298...]        # the true y(1) is 0.56
rk4("decay", [50.0], [2.0], 1.0, 20)                 -> [0.55632610939...]
```

### Follow-up: stiffness
With \(\lambda = 50\) and \(h = 0.05\), Euler's answer is 3325 although the true solution never leaves \([0, 2]\).
**Backward Euler** evaluates \(f\) at the end of the step instead: \(y_{k+1} = y_k + h\,f(t_{k+1}, y_{k+1})\).
Implement it for the `decay` equation (solve the step equation for \(y_{k+1}\) exactly) and return \(y(t_1)\).

```
backward_euler_decay(lam: float, y0: float, t1: float, steps: int) -> float
```

```
backward_euler_decay(50.0, 2.0, 1.0, 20)    -> 0.55661570941...
```

### Constraints
- \(1 \le \text{steps} \le 5000\), \(0 < t_1 \le 40\), \(0 \le \lambda \le 10^6\); the tests include step sizes
  beyond each method's stability limit (the answer is then whatever the method produces, however large).
- Each component is checked to a relative \(10^{-9}\) (absolute \(10^{-12}\)) against the method's own output, so
  a more accurate method fails where it differs.

### What the interviewer is probing
- Do you know the global orders (1 for Euler, 4 for RK4), and what halving \(h\) does to each error?
- Can you explain why Euler explodes on \(y' = -\lambda y\) once \(h\lambda > 2\), and what "stiff" means?
- Do you get the stage times right for a time-dependent \(f\), and can you turn an implicit step into an explicit
  formula when \(f\) is linear in \(y\)?
