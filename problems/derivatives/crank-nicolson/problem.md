---
title: Crank–Nicolson for the Black–Scholes PDE
difficulty: Hard
order: 23
minutes: 50
tags: crank-nicolson, finite differences, pde
refs: Zhou, ch. 6.1 (Black-Scholes-Merton differential equation) and 7.3 (Finite difference method)
---
Trees are explicit finite-difference schemes in disguise. Solving the Black–Scholes PDE on a grid with an implicit
scheme is the industrial version: unconditionally stable, second order in time and space, and the same machinery
prices barriers, American options and local-vol models. Implement Crank–Nicolson exactly as specified, so the
answer can be checked against a dense solve of the same equations.

**The PDE.** In time to expiry \(\tau = T - t\), the option value \(V(S, \tau)\) satisfies

$$V_\tau = \tfrac12\sigma^2S^2V_{SS} + (r - q)SV_S - rV,\qquad V(S, 0) = \text{payoff}(S).$$

**The grid.** \(S_j = j\,\Delta S\), \(j = 0, \dots, M\), \(\Delta S = S_{max}/M\); \(\tau_n = n\,\Delta\tau\), \(n = 0, \dots, N\), \(\Delta\tau = T/N\).

**The operator.** At interior nodes \(j = 1, \dots, M - 1\), central differences give
\((LV)_j = a_jV_{j-1} + b_jV_j + c_jV_{j+1}\) with
\(a_j = \tfrac12(\sigma^2j^2 - (r - q)j)\), \(b_j = -\sigma^2j^2 - r\), \(c_j = \tfrac12(\sigma^2j^2 + (r - q)j)\).

**The scheme.** For each step, \((I - \tfrac12\Delta\tau L)V^{n+1} = (I + \tfrac12\Delta\tau L)V^n\) at the interior nodes, where
\(V_0^{n+1}\) and \(V_M^{n+1}\) are the boundary values at \(\tau_{n+1}\):
- call: \(V_0 = 0\), \(V_M = S_{max}e^{-q\tau} - Ke^{-r\tau}\);
- put: \(V_0 = Ke^{-r\tau}\), \(V_M = 0\).

**The answer.** \(V^N\) interpolated linearly in \(S\) between the two grid nodes around \(S_0\).

```
cn_price(S0, K, T, r, q, sigma, kind, S_max, M, N) -> float
```

### Example
```
cn_price(100, 100, 1, 0.05, 0, 0.2, "call", 300, 100, 100)  -> 10.46573391...
cn_price(100, 100, 1, 0.05, 0, 0.2, "call", 400, 400, 400)  -> 10.44811396...    # Black-Scholes: 10.4505836
cn_price(100, 100, 1, 0.05, 0, 0.2, "call", 400, 800, 800)  -> 10.44996638...    # error down by 4
```

### Follow-up: the theta scheme
Replace \(\tfrac12\) by \(\theta\) on the left and \(1 - \theta\) on the right: \((I - \theta\Delta\tau L)V^{n+1} = (I + (1 - \theta)\Delta\tau L)V^n\).
\(\theta = 0\) is explicit (no solve, but stable only when \(\Delta\tau\) is small against \(\Delta S^2/(\sigma S)^2\)), \(\theta = 1\) is fully
implicit.

```
theta_scheme_price(S0, K, T, r, q, sigma, kind, S_max, M, N, theta) -> float
```

### Constraints
- \(10 \le M \le 800\), \(10 \le N \le 800\); \(S_{max} \ge 2\max(S_0, K)\), \(0 < S_0 < S_{max}\); \(0.05 \le T \le 3\),
  \(0 \le r \le 0.1\), \(0 \le q \le 0.05\), \(0.1 \le \sigma \le 0.6\); \(0 \le \theta \le 1\), and explicit tests are on stable grids.
- Most tests compare with the exact output of this scheme at a relative tolerance of \(10^{-9}\); a few (named so)
  compare with the Black–Scholes closed form at a tolerance the grid achieves (\(1.5 \times 10^{-4}\) to \(10^{-3}\)). A run
  must solve each step in \(O(M)\): \(M = N = 800\) has to finish in well under a second or two.

### What the interviewer is probing
- Can you discretise the PDE, set up the tridiagonal system with its boundary terms, and solve it in \(O(M)\)?
- Do you know the stability and accuracy of explicit, implicit and Crank–Nicolson, and why CN can oscillate near a
  kink (and what Rannacher smoothing does about it)?
- Do you know the error is \(O(\Delta S^2 + \Delta\tau^2)\), and how to check it by refining the grid?
