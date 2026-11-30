---
title: CRR Trees and Their Wobble
difficulty: Medium
order: 8
minutes: 20
tags: binomial tree, lattice convergence, black-scholes
---
The Cox–Ross–Rubinstein tree is the first numerical method anyone learns for options, and its error is a
classic interview topic: it converges to Black–Scholes like \(1/n\), but not smoothly. The price zig-zags between
even and odd step counts, because the strike falls in a different place relative to the final nodes.

Build an \(n\)-step CRR tree for a European option: \(\Delta t = T/n\), \(u = e^{\sigma\sqrt{\Delta t}}\), \(d = 1/u\),
risk-neutral up probability \(p = (e^{(r-q)\Delta t} - d)/(u - d)\), one-step discount \(e^{-r\Delta t}\). The stock pays a
continuous yield \(q\); \(r\) is continuously compounded.

```
crr_price(S, K, T, r, q, sigma, n, kind) -> float or None
crr_error(S, K, T, r, q, sigma, n, kind) -> float or None    # crr_price minus the Black-Scholes price
```

Return `None` if \(p \le 0\) or \(p \ge 1\) (the tree is too coarse for the drift). `kind` is `"call"` or `"put"`.

### Example
```
crr_price(100, 100, 1, 0, 0, 0.22314355131420976, 1, "call") -> 11.1111...    # u = 1.25, d = 0.8, p = 4/9
crr_price(100, 100, 1, 0.05, 0, 0.2, 100, "call")            -> 10.4306117...
crr_error(100, 100, 1, 0.05, 0, 0.2, 100, "call")            -> -0.0199719...
crr_error(100, 100, 1, 0.05, 0, 0.2, 101, "call")            -> 0.0173711...
crr_price(100, 100, 1, 0.2, 0, 0.01, 2, "call")              -> None
```

### Follow-up: averaging neighbours
The error alternates in sign between \(n\) and \(n + 1\) at the money. Return the average of the two tree prices.

```
crr_smoothed(S, K, T, r, q, sigma, n, kind) -> float or None    # (crr_price(n) + crr_price(n + 1)) / 2
```
Return `None` if either tree is invalid.

### Constraints
- \(1 \le n \le 2000\); \(1 \le S, K \le 10^4\), \(0.3 \le K/S \le 3\), \(0.01 \le T \le 10\), \(|r|, q \le 0.2\),
  \(0.005 \le \sigma \le 1.5\).
- `crr_price` and `crr_smoothed` are compared with a relative tolerance of \(10^{-9}\); `crr_error` with a relative
  tolerance of \(10^{-6}\) and an absolute tolerance of \(10^{-10}\). A run of all tests takes a few seconds with an
  \(O(n^2)\) backward induction in plain Python, under a second with an \(O(n)\) method.

### What the interviewer is probing
- Do you know the CRR parametrisation and why \(p\) can leave \((0, 1)\)?
- Do you know that the error is \(O(1/n)\) with an oscillating leading term, and where the oscillation comes from?
- Can you price a European option on a tree in \(O(n)\) instead of \(O(n^2)\)?
